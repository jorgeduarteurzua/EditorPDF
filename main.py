"""Editor de PDF - interfaz PySide6 + PyMuPDF."""
import os
import sys

import pymupdf
from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import (
    QAction, QActionGroup, QColor, QFont, QFontDatabase, QImage, QKeySequence, QPainter, QPen,
)
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QColorDialog, QDialog, QDialogButtonBox, QDoubleSpinBox,
    QFileDialog, QFontComboBox, QFormLayout, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QPlainTextEdit, QPushButton, QScrollArea, QSpinBox, QToolBar, QVBoxLayout, QWidget,
)

from pdf_ops import PdfEditor, TextStyle

(TOOL_SELECT, TOOL_EDIT, TOOL_REGION, TOOL_TEXT,
 TOOL_IMAGE, TOOL_RECT, TOOL_HIGHLIGHT) = range(7)
DRAG_TOOLS = (TOOL_REGION, TOOL_IMAGE, TOOL_RECT, TOOL_HIGHLIGHT)


class TextDialog(QDialog):
    """Texto + fuente, tamaño, negrita, cursiva, subrayado y color."""

    def __init__(self, parent, title: str, text: str, style: TextStyle) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(480, 380)
        self._color = tuple(style.color)

        self.edit = QPlainTextEdit(text)
        self.font_box = QFontComboBox()
        families = {f.lower().replace(" ", ""): f for f in QFontDatabase.families()}
        match = families.get(style.family.lower().replace(" ", ""))
        self.font_box.setCurrentFont(QFont(match or style.family))
        self.size_box = QDoubleSpinBox()
        self.size_box.setRange(4, 300)
        self.size_box.setValue(style.size)
        self.bold = QCheckBox("Negrita")
        self.bold.setChecked(style.bold)
        self.italic = QCheckBox("Cursiva")
        self.italic.setChecked(style.italic)
        self.underline = QCheckBox("Subrayado")
        self.underline.setChecked(style.underline)
        self.color_btn = QPushButton("Color")
        self.color_btn.clicked.connect(self._pick_color)

        opts = QHBoxLayout()
        for w in (self.bold, self.italic, self.underline, self.color_btn):
            opts.addWidget(w)
        form = QFormLayout()
        form.addRow("Fuente:", self.font_box)
        form.addRow("Tamaño:", self.size_box)
        form.addRow("Estilo:", opts)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.edit)
        layout.addWidget(buttons)

        for sig in (self.font_box.currentFontChanged, self.size_box.valueChanged,
                    self.bold.toggled, self.italic.toggled, self.underline.toggled):
            sig.connect(self._preview)
        self._preview()

    def _pick_color(self) -> None:
        c = QColorDialog.getColor(QColor.fromRgbF(*self._color), self, "Color del texto")
        if c.isValid():
            self._color = (c.redF(), c.greenF(), c.blueF())
            self._preview()

    def _preview(self, *_args) -> None:
        f = QFont(self.font_box.currentFont())
        f.setPointSizeF(min(self.size_box.value(), 36))
        f.setBold(self.bold.isChecked())
        f.setItalic(self.italic.isChecked())
        f.setUnderline(self.underline.isChecked())
        self.edit.setFont(f)
        r, g, b = (int(v * 255) for v in self._color)
        # fondo claro u oscuro según el color del texto, para que siempre sea legible
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        bg = "#2b2b2b" if luminance > 160 else "#ffffff"
        self.edit.setStyleSheet(
            f"QPlainTextEdit {{ color: rgb({r},{g},{b}); background: {bg}; "
            f"selection-background-color: #3d7edb; selection-color: #ffffff; }}")
        self.color_btn.setStyleSheet(f"background: rgb({r},{g},{b}); color: "
                                     f"{'white' if (r + g + b) < 380 else 'black'};")

    def result_data(self) -> tuple[str, TextStyle]:
        return self.edit.toPlainText(), TextStyle(
            family=self.font_box.currentFont().family(),
            size=self.size_box.value(),
            bold=self.bold.isChecked(),
            italic=self.italic.isChecked(),
            underline=self.underline.isChecked(),
            color=self._color,
        )


class PageView(QWidget):
    """Muestra una página y reenvía clics/arrastres a la ventana principal."""

    def __init__(self, owner: "MainWindow") -> None:
        super().__init__()
        self.owner = owner
        self.image: QImage | None = None
        self._start: QPoint | None = None
        self._end: QPoint | None = None
        self.setMouseTracking(True)

    def set_image(self, image: QImage) -> None:
        self.image = image
        self.setFixedSize(image.size())
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        if self.image:
            p.drawImage(0, 0, self.image)
        if self._start and self._end:
            p.setPen(QPen(QColor(0, 120, 215), 1, Qt.DashLine))
            p.setBrush(QColor(0, 120, 215, 40))
            p.drawRect(QRect(self._start, self._end).normalized())

    def mousePressEvent(self, e) -> None:
        if e.button() == Qt.LeftButton and self.image:
            self._start = self._end = e.position().toPoint()

    def mouseMoveEvent(self, e) -> None:
        if self._start and self.owner.tool in DRAG_TOOLS:
            self._end = e.position().toPoint()
            self.update()

    def mouseReleaseEvent(self, e) -> None:
        if e.button() != Qt.LeftButton or not self._start:
            return
        start, end = self._start, e.position().toPoint()
        self._start = self._end = None
        self.update()
        if self.owner.tool in DRAG_TOOLS:
            rect = QRect(start, end).normalized()
            if rect.width() > 4 and rect.height() > 4:
                self.owner.on_drag(rect)
        else:
            self.owner.on_click(end)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Editor de PDF")
        self.resize(1100, 800)
        self.ed = PdfEditor()
        self.page = 0
        self.zoom = 1.5
        self.tool = TOOL_SELECT
        self.last_style = TextStyle()  # estilo por defecto al añadir texto nuevo

        self.view = PageView(self)
        scroll = QScrollArea()
        scroll.setWidget(self.view)
        scroll.setAlignment(Qt.AlignCenter)
        scroll.setStyleSheet("background:#555;")
        self.setCentralWidget(scroll)
        self.status = QLabel("Abre un PDF para comenzar")
        self.statusBar().addWidget(self.status)

        self._build_menu_and_toolbar()
        self._refresh_state()

    # ---------- construcción de UI ----------
    def _act(self, text, slot, shortcut=None, checkable=False) -> QAction:
        a = QAction(text, self)
        a.setCheckable(checkable)
        if shortcut:
            a.setShortcut(QKeySequence(shortcut))
        a.triggered.connect(slot)
        return a

    def _build_menu_and_toolbar(self) -> None:
        self.a_open = self._act("Abrir…", self.open_file, "Ctrl+O")
        self.a_save = self._act("Guardar", self.save, "Ctrl+S")
        self.a_saveas = self._act("Guardar como…", self.save_as, "Ctrl+Shift+S")
        self.a_undo = self._act("Deshacer", self.undo, "Ctrl+Z")
        self.a_prev = self._act("◀ Anterior", lambda: self.goto(self.page - 1), "PgUp")
        self.a_next = self._act("Siguiente ▶", lambda: self.goto(self.page + 1), "PgDown")
        self.a_zin = self._act("Zoom +", lambda: self.set_zoom(self.zoom * 1.2), "Ctrl+=")
        self.a_zout = self._act("Zoom −", lambda: self.set_zoom(self.zoom / 1.2), "Ctrl+-")
        self.a_rot = self._act("Rotar página", self.rotate)
        self.a_del = self._act("Eliminar página", self.delete_page)
        self.a_blank = self._act("Insertar página en blanco", self.insert_blank)

        tool_defs = [
            ("Seleccionar", TOOL_SELECT), ("Editar línea", TOOL_EDIT),
            ("Reemplazar selección", TOOL_REGION), ("Añadir texto", TOOL_TEXT), ("Insertar imagen", TOOL_IMAGE),
            ("Rectángulo", TOOL_RECT), ("Resaltar", TOOL_HIGHLIGHT),
        ]
        group = QActionGroup(self)
        self.tool_actions = []
        for name, tool in tool_defs:
            a = self._act(name, lambda _=False, t=tool: self.set_tool(t), checkable=True)
            group.addAction(a)
            self.tool_actions.append(a)
        self.tool_actions[0].setChecked(True)

        m = self.menuBar()
        fm = m.addMenu("Archivo")
        fm.addActions([self.a_open, self.a_save, self.a_saveas])
        em = m.addMenu("Editar")
        em.addAction(self.a_undo)
        em.addSeparator()
        em.addActions(self.tool_actions)
        pm = m.addMenu("Página")
        pm.addActions([self.a_rot, self.a_del, self.a_blank])
        hm = m.addMenu("Acerca de")
        hm.addAction(self._act("Desarrollado por…", self.show_about))

        tb = QToolBar("Principal")
        tb.setMovable(False)
        self.addToolBar(tb)
        tb.addActions([self.a_open, self.a_save, self.a_undo])
        tb.addSeparator()
        tb.addActions(self.tool_actions)
        tb.addSeparator()
        tb.addActions([self.a_prev])
        self.page_box = QSpinBox()
        self.page_box.setMinimum(1)
        self.page_box.editingFinished.connect(lambda: self.goto(self.page_box.value() - 1))
        tb.addWidget(self.page_box)
        self.page_total = QLabel(" / 0 ")
        tb.addWidget(self.page_total)
        tb.addActions([self.a_next, self.a_zout, self.a_zin])

    def show_about(self) -> None:
        box = QMessageBox(self)
        box.setWindowTitle("Acerca de")
        box.setIcon(QMessageBox.Information)
        box.setTextFormat(Qt.RichText)
        box.setText(
            "<h3>Editor de PDF</h3>"
            "<p>Desarrollado por <b>Jorge Duarte</b></p>"
            "<p>Email: <a href='mailto:jorge.duarte.urzua@gmail.com'>"
            "jorge.duarte.urzua@gmail.com</a><br>"
            "GitHub: <a href='https://github.com/jorgeduarteurzua'>"
            "github.com/jorgeduarteurzua</a><br>"
            "LinkedIn: <a href='https://www.linkedin.com/in/jorge-duarte-urz%C3%BAa-75532043/'>"
            "Jorge Duarte Urzúa</a></p>"
        )
        box.setTextInteractionFlags(Qt.TextBrowserInteraction)
        box.exec()

    # ---------- estado ----------
    def _refresh_state(self) -> None:
        has = self.ed.doc is not None
        for a in [self.a_save, self.a_saveas, self.a_prev, self.a_next, self.a_zin,
                  self.a_zout, self.a_rot, self.a_del, self.a_blank, *self.tool_actions]:
            a.setEnabled(has)
        self.a_undo.setEnabled(has and self.ed.can_undo())
        self.page_box.setEnabled(has)
        if has:
            self.page_box.setMaximum(self.ed.page_count)
            self.page_box.setValue(self.page + 1)
            self.page_total.setText(f" / {self.ed.page_count} ")
            name = os.path.basename(self.ed.path or "")
            self.setWindowTitle(f"Editor de PDF - {name}{' *' if self.ed.modified else ''}")

    def render(self) -> None:
        if not self.ed.doc:
            return
        pix = self.ed.render(self.page, self.zoom)
        img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888).copy()
        self.view.set_image(img)
        self._refresh_state()

    def set_tool(self, tool: int) -> None:
        self.tool = tool
        hints = {
            TOOL_SELECT: "Modo selección",
            TOOL_EDIT: "Haz clic sobre una línea de texto para editarla",
            TOOL_REGION: "Arrastra un rectángulo: se borra lo que contiene y escribes el nuevo texto",
            TOOL_TEXT: "Haz clic donde quieras añadir texto",
            TOOL_IMAGE: "Arrastra un área y elige la imagen",
            TOOL_RECT: "Arrastra para dibujar un rectángulo",
            TOOL_HIGHLIGHT: "Arrastra sobre el texto para resaltarlo",
        }
        self.status.setText(hints[tool])
        self.view.setCursor(Qt.ArrowCursor if tool == TOOL_SELECT else Qt.CrossCursor)

    def goto(self, n: int) -> None:
        if self.ed.doc and 0 <= n < self.ed.page_count:
            self.page = n
        self.render()

    def set_zoom(self, z: float) -> None:
        self.zoom = max(0.3, min(5.0, z))
        self.render()

    # ---------- archivo ----------
    def _confirm_discard(self) -> bool:
        if not self.ed.modified:
            return True
        r = QMessageBox.question(self, "Cambios sin guardar",
                                 "Hay cambios sin guardar. ¿Descartarlos?")
        return r == QMessageBox.Yes

    def open_file(self) -> None:
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Abrir PDF", "", "Archivos PDF (*.pdf)")
        if not path:
            return
        try:
            self.ed.open(path)
        except Exception as ex:
            QMessageBox.critical(self, "Error al abrir", str(ex))
            return
        self.page = 0
        self.render()
        self.status.setText(f"Abierto: {path}")

    def save(self) -> None:
        if self.ed.path:
            self._do_save(self.ed.path)

    def save_as(self) -> None:
        default = os.path.splitext(self.ed.path or "documento")[0] + "_editado.pdf"
        path, _ = QFileDialog.getSaveFileName(self, "Guardar como", default, "Archivos PDF (*.pdf)")
        if path:
            self._do_save(path)

    def _do_save(self, path: str) -> None:
        try:
            self.ed.save(path)
        except Exception as ex:
            QMessageBox.critical(self, "Error al guardar", str(ex))
            return
        self._refresh_state()
        self.status.setText(f"Guardado: {path}")

    def closeEvent(self, event) -> None:
        if self._confirm_discard():
            event.accept()
        else:
            event.ignore()

    # ---------- acciones de edición ----------
    def _guard(self, fn, *args) -> None:
        try:
            fn(*args)
        except Exception as ex:
            QMessageBox.critical(self, "Error", str(ex))
        self.render()

    def undo(self) -> None:
        self.ed.undo()
        self.page = min(self.page, self.ed.page_count - 1)
        self.render()

    def rotate(self) -> None:
        self._guard(self.ed.rotate_page, self.page, 90)

    def delete_page(self) -> None:
        if QMessageBox.question(self, "Eliminar página",
                                f"¿Eliminar la página {self.page + 1}?") != QMessageBox.Yes:
            return
        self._guard(self.ed.delete_page, self.page)
        self.page = min(self.page, self.ed.page_count - 1)
        self.render()

    def insert_blank(self) -> None:
        self._guard(self.ed.insert_blank_page, self.page)
        self.goto(self.page + 1)

    def on_click(self, pos: QPoint) -> None:
        if not self.ed.doc:
            return
        pt = self.ed.to_page_point(self.page, pos.x() / self.zoom, pos.y() / self.zoom)
        if self.tool == TOOL_EDIT:
            info = self.ed.find_line(self.page, pt)
            if not info:
                self.status.setText("No hay texto editable en ese punto (¿PDF escaneado?)")
                return
            dlg = TextDialog(self, "Editar línea", info["text"], info["style"])
            if dlg.exec():
                text, style = dlg.result_data()
                self.last_style = style
                self._guard(self.ed.replace_line, self.page, info, text, style)
        elif self.tool == TOOL_TEXT:
            dlg = TextDialog(self, "Añadir texto", "", self.last_style)
            if dlg.exec():
                text, style = dlg.result_data()
                self.last_style = style
                if text.strip():
                    self._guard(self.ed.add_text, self.page, pt, text, style)

    def on_drag(self, rect: QRect) -> None:
        z = self.zoom
        r = pymupdf.Rect(rect.left() / z, rect.top() / z, rect.right() / z, rect.bottom() / z)
        r = self.ed.to_page_rect(self.page, r)
        if self.tool == TOOL_REGION:
            old_text, old_style = self.ed.read_region(self.page, r)
            dlg = TextDialog(self, "Reemplazar selección", old_text, old_style or self.last_style)
            if dlg.exec():
                text, style = dlg.result_data()
                self.last_style = style
                self._guard(self.ed.replace_region, self.page, r, text, style)
        elif self.tool == TOOL_IMAGE:
            path, _ = QFileDialog.getOpenFileName(
                self, "Elegir imagen", "", "Imágenes (*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff)")
            if path:
                self._guard(self.ed.add_image, self.page, r, path)
        elif self.tool == TOOL_RECT:
            self._guard(self.ed.add_rect, self.page, r)
        elif self.tool == TOOL_HIGHLIGHT:
            self._guard(self.ed.highlight, self.page, r)


def main() -> None:
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        win.ed.open(sys.argv[1])
        win.render()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
