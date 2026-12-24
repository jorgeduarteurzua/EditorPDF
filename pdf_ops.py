"""Lógica de edición de PDF (sin dependencias de interfaz gráfica)."""
from __future__ import annotations

import re
from dataclasses import dataclass

import pymupdf

from fonts import base14_for, resolve_font_file

MAX_UNDO = 30
_SUBSET_PREFIX = re.compile(r"^[A-Z]{6}\+")


@dataclass
class TextStyle:
    family: str = "Arial"
    size: float = 14.0
    bold: bool = False
    italic: bool = False
    underline: bool = False
    color: tuple = (0.0, 0.0, 0.0)


def _rgb(color_int: int) -> tuple[float, float, float]:
    return (
        ((color_int >> 16) & 255) / 255,
        ((color_int >> 8) & 255) / 255,
        (color_int & 255) / 255,
    )


def style_from_span(span: dict) -> TextStyle:
    """Deduce el estilo de un fragmento de texto del PDF (fuente, tamaño, color...)."""
    raw = _SUBSET_PREFIX.sub("", span.get("font", ""))
    low = raw.lower()
    flags = span.get("flags", 0)
    family = re.split(r"[-,]", raw)[0]
    # separa "TimesNewRoman" -> "Times New Roman"
    family = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", family).strip() or "Arial"
    # equivalentes habituales en Windows
    family = {"Helvetica": "Arial", "Times": "Times New Roman", "Times Roman": "Times New Roman",
              "Courier": "Courier New"}.get(family, family)
    return TextStyle(
        family=family,
        size=round(span.get("size", 14.0), 1),
        bold=bool(flags & 16) or "bold" in low,
        italic=bool(flags & 2) or "italic" in low or "oblique" in low,
        underline=False,
        color=_rgb(span.get("color", 0)),
    )


class PdfEditor:
    def __init__(self) -> None:
        self.doc: pymupdf.Document | None = None
        self.path: str | None = None
        self._undo: list[bytes] = []
        self.modified = False

    # ---- archivo ----
    def open(self, path: str) -> None:
        doc = pymupdf.open(path)
        if doc.needs_pass:
            doc.close()
            raise ValueError("El PDF está protegido con contraseña.")
        if self.doc:
            self.doc.close()
        self.doc = doc
        self.path = path
        self._undo.clear()
        self.modified = False

    def save(self, path: str) -> None:
        assert self.doc
        data = self.doc.tobytes(garbage=3, deflate=True)
        with open(path, "wb") as f:  # permite sobrescribir el archivo abierto
            f.write(data)
        self.path = path
        self.modified = False

    @property
    def page_count(self) -> int:
        return len(self.doc) if self.doc else 0

    # ---- deshacer ----
    def _snapshot(self) -> None:
        assert self.doc
        self._undo.append(self.doc.tobytes())
        if len(self._undo) > MAX_UNDO:
            self._undo.pop(0)
        self.modified = True

    def can_undo(self) -> bool:
        return bool(self._undo)

    def undo(self) -> None:
        if not self._undo:
            return
        self.doc.close()
        self.doc = pymupdf.open("pdf", self._undo.pop())
        self.modified = True

    # ---- render y coordenadas ----
    def render(self, page_no: int, zoom: float) -> pymupdf.Pixmap:
        page = self.doc[page_no]
        return page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)

    def to_page_point(self, page_no: int, x: float, y: float) -> pymupdf.Point:
        """Coordenadas de la vista (sin zoom) -> coordenadas internas de la página."""
        return pymupdf.Point(x, y) * self.doc[page_no].derotation_matrix

    def to_page_rect(self, page_no: int, rect: pymupdf.Rect) -> pymupdf.Rect:
        return (rect * self.doc[page_no].derotation_matrix).normalize()

    # ---- lectura de texto ----
    def find_line(self, page_no: int, point: pymupdf.Point) -> dict | None:
        """Línea de texto bajo el punto: {bbox, text, style, origin}."""
        page = self.doc[page_no]
        data = page.get_text("dict", flags=pymupdf.TEXT_PRESERVE_WHITESPACE)
        for block in data["blocks"]:
            if block.get("type") != 0:
                continue
            for line in block["lines"]:
                bbox = pymupdf.Rect(line["bbox"])
                if bbox.contains(point) and line["spans"]:
                    spans = line["spans"]
                    return {
                        "bbox": bbox,
                        "text": "".join(s["text"] for s in spans),
                        "style": style_from_span(spans[0]),
                        "origin": pymupdf.Point(spans[0]["origin"]),
                    }
        return None

    def read_region(self, page_no: int, rect: pymupdf.Rect) -> tuple[str, TextStyle | None]:
        """Texto dentro del rectángulo y estilo del primer fragmento (None si no hay texto)."""
        page = self.doc[page_no]
        text = page.get_text("text", clip=rect).strip("\n")
        style = None
        for block in page.get_text("dict", clip=rect)["blocks"]:
            if block.get("type") != 0:
                continue
            for line in block["lines"]:
                for span in line["spans"]:
                    if span["text"].strip():
                        style = style_from_span(span)
                        break
                if style:
                    break
            if style:
                break
        return text, style

    # ---- escritura de texto ----
    def _background_color(self, page: pymupdf.Page, rect: pymupdf.Rect) -> tuple:
        """Color de fondo junto al borde izquierdo del área (blanco si no se puede leer)."""
        try:
            clip = pymupdf.Rect(rect.x0 - 3, rect.y0 + 1, rect.x0 - 2, rect.y0 + 2) & page.rect
            if clip.is_empty:
                return (1, 1, 1)
            r, g, b = page.get_pixmap(clip=clip, alpha=False).pixel(0, 0)[:3]
            return (r / 255, g / 255, b / 255)
        except Exception:
            return (1, 1, 1)

    def _erase(self, page: pymupdf.Page, rect: pymupdf.Rect) -> None:
        page.add_redact_annot(rect, fill=self._background_color(page, rect))
        page.apply_redactions(
            images=pymupdf.PDF_REDACT_IMAGE_NONE,
            graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
        )

    @staticmethod
    def _font_for(page: pymupdf.Page, style: TextStyle) -> tuple[str, pymupdf.Font]:
        """Registra la fuente en la página y devuelve (nombre interno, Font para medir)."""
        path = resolve_font_file(style.family, style.bold, style.italic)
        if path:
            name = "F" + re.sub(r"\W", "", f"{style.family}{int(style.bold)}{int(style.italic)}")
            page.insert_font(fontname=name, fontfile=path)
            return name, pymupdf.Font(fontfile=path)
        name = base14_for(style.family, style.bold, style.italic)
        return name, pymupdf.Font(name)

    @staticmethod
    def _wrap(text: str, font: pymupdf.Font, size: float, max_width: float | None) -> list[str]:
        lines: list[str] = []
        for paragraph in text.split("\n"):
            if not max_width:
                lines.append(paragraph)
                continue
            current = ""
            for word in paragraph.split(" "):
                trial = f"{current} {word}" if current else word
                if current and font.text_length(trial, size) > max_width:
                    lines.append(current)
                    current = word
                else:
                    current = trial
            lines.append(current)
        return lines

    def _draw_text(self, page: pymupdf.Page, x: float, baseline: float, text: str,
                   style: TextStyle, max_width: float | None = None) -> None:
        name, font = self._font_for(page, style)
        size = style.size
        line_h = (font.ascender - font.descender) * size
        for i, line in enumerate(self._wrap(text, font, size, max_width)):
            y = baseline + i * line_h
            if not line:
                continue
            page.insert_text(pymupdf.Point(x, y), line, fontname=name,
                             fontsize=size, color=style.color)
            if style.underline:
                w = font.text_length(line, size)
                uy = y + size * 0.12
                page.draw_line(pymupdf.Point(x, uy), pymupdf.Point(x + w, uy),
                               color=style.color, width=max(0.5, size / 18))

    def _ascent(self, page: pymupdf.Page, style: TextStyle) -> float:
        return self._font_for(page, style)[1].ascender * style.size

    # ---- operaciones públicas de texto ----
    def replace_line(self, page_no: int, info: dict, new_text: str, style: TextStyle) -> None:
        """Borra la línea original y escribe el nuevo texto en su misma posición."""
        self._snapshot()
        page = self.doc[page_no]
        inner = pymupdf.Rect(info["bbox"])
        inner.x0 += 0.3
        inner.x1 -= 0.3
        self._erase(page, inner)
        if new_text.strip():
            self._draw_text(page, info["origin"].x, info["origin"].y, new_text, style)

    def replace_region(self, page_no: int, rect: pymupdf.Rect, new_text: str,
                       style: TextStyle) -> None:
        """Borra todo el texto dentro del rectángulo y escribe el nuevo ajustado a su ancho."""
        self._snapshot()
        page = self.doc[page_no]
        self._erase(page, rect)
        if new_text.strip():
            baseline = rect.y0 + self._ascent(page, style)
            self._draw_text(page, rect.x0, baseline, new_text, style, max_width=rect.width)

    def add_text(self, page_no: int, point: pymupdf.Point, text: str, style: TextStyle) -> None:
        """Escribe texto con su esquina superior izquierda en el punto indicado."""
        self._snapshot()
        page = self.doc[page_no]
        self._draw_text(page, point.x, point.y + self._ascent(page, style), text, style)

    # ---- imágenes y formas ----
    def add_image(self, page_no: int, rect: pymupdf.Rect, image_path: str) -> None:
        self._snapshot()
        self.doc[page_no].insert_image(rect, filename=image_path, keep_proportion=True)

    def add_rect(self, page_no: int, rect: pymupdf.Rect, color=(1, 0, 0), width: float = 2) -> None:
        self._snapshot()
        self.doc[page_no].draw_rect(rect, color=color, width=width)

    def highlight(self, page_no: int, rect: pymupdf.Rect) -> None:
        self._snapshot()
        page = self.doc[page_no]  # la página debe seguir viva mientras se usa la anotación
        annot = page.add_highlight_annot(rect)
        annot.update()

    # ---- páginas ----
    def delete_page(self, page_no: int) -> None:
        if self.page_count <= 1:
            raise ValueError("No se puede eliminar la única página del documento.")
        self._snapshot()
        self.doc.delete_page(page_no)

    def rotate_page(self, page_no: int, degrees: int = 90) -> None:
        self._snapshot()
        page = self.doc[page_no]
        page.set_rotation((page.rotation + degrees) % 360)

    def insert_blank_page(self, after_page_no: int) -> None:
        self._snapshot()
        ref = self.doc[after_page_no].rect
        self.doc.new_page(after_page_no + 1, width=ref.width, height=ref.height)
