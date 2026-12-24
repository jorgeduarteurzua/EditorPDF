"""Genera las capturas del manual de usuario (docs/img/*.png) usando la propia aplicación.

Uso (desde la raíz del proyecto):  python docs/generar_capturas.py
Abre brevemente la ventana de la aplicación; no hace falta tocar nada.
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "docs", "img")
os.makedirs(OUT, exist_ok=True)

import pymupdf  # noqa: E402
from PySide6.QtCore import QPoint, QRect, Qt, QTimer  # noqa: E402
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication, QToolBar  # noqa: E402

import main  # noqa: E402
from pdf_ops import TextStyle  # noqa: E402

RED = QColor(235, 0, 140)  # magenta: no se confunde con el rojo del PDF ni con la interfaz
MARGIN = 22
app = QApplication([])


# ---------------------------------------------------------------- utilidades
def annotate(src: QPixmap, items: list) -> QPixmap:
    """Dibuja marcas numeradas sobre la captura. items: (QRect | QPoint, número).

    Añade un margen alrededor para que las marcas del borde no queden cortadas.
    """
    dpr = src.devicePixelRatio()
    logical = src.deviceIndependentSize()
    pix = QPixmap(int((logical.width() + 2 * MARGIN) * dpr), int((logical.height() + 2 * MARGIN) * dpr))
    pix.setDevicePixelRatio(dpr)
    pix.fill(QColor(245, 245, 245))
    p = QPainter(pix)
    p.drawPixmap(MARGIN, MARGIN, src)
    p.translate(MARGIN, MARGIN)
    p.setRenderHint(QPainter.Antialiasing)
    font = QFont("Segoe UI", 10)
    font.setBold(True)
    p.setFont(font)
    for target, num in items:
        if isinstance(target, QRect):
            p.setPen(QPen(RED, 3))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(target.adjusted(-3, -3, 3, 3), 4, 4)
            c = target.topLeft() + QPoint(-3, -3)
        else:
            p.setPen(QPen(RED, 3))
            p.setBrush(QColor(235, 0, 140, 70))
            p.drawEllipse(target, 14, 14)
            c = target + QPoint(14, -14)
        p.setPen(Qt.NoPen)
        p.setBrush(RED)
        p.drawEllipse(c, 11, 11)
        p.setPen(Qt.white)
        p.drawText(QRect(c.x() - 11, c.y() - 11, 22, 22), Qt.AlignCenter, str(num))
    p.end()
    return pix


def save(pix: QPixmap, name: str) -> None:
    pix.save(os.path.join(OUT, name), "PNG")
    print("OK", name)


def settle() -> None:
    for _ in range(5):
        app.processEvents()


def win_rect(w, widget) -> QRect:
    return QRect(widget.mapTo(w, QPoint(0, 0)), widget.size())


def shot(w, items=None):
    settle()
    pix = w.grab()
    return annotate(pix, items) if items else pix


def tool_rect(w, action) -> QRect:
    tb = w.findChild(QToolBar)
    return win_rect(w, tb.widgetForAction(action))


def page_pt(w, x: float, y: float) -> QPoint:
    """Punto del PDF (puntos) -> coordenadas de la ventana."""
    return w.view.mapTo(w, QPoint(int(x * w.zoom), int(y * w.zoom)))


def page_rect(w, r: pymupdf.Rect) -> QRect:
    z = w.zoom
    tl = w.view.mapTo(w, QPoint(int(r.x0 * z), int(r.y0 * z)))
    return QRect(tl, QPoint(tl.x() + int(r.width * z), tl.y() + int(r.height * z)))


def dialog_shot(dlg, name, items_fn=None) -> None:
    """items_fn: función que devuelve las marcas, llamada cuando el diálogo ya está dibujado."""
    dlg.show()
    settle()
    items = items_fn() if items_fn else None
    save(annotate(dlg.grab(), items) if items else dlg.grab(), name)
    dlg.close()


# ---------------------------------------------------------------- PDF de ejemplo
tmp = tempfile.mkdtemp()
src = os.path.join(tmp, "informe.pdf")
logo = os.path.join(tmp, "logo.png")

lg = QPixmap(240, 160)
lg.fill(QColor(40, 110, 200))
pp = QPainter(lg)
pp.setPen(Qt.white)
f = QFont("Segoe UI", 28)
f.setBold(True)
pp.setFont(f)
pp.drawText(lg.rect(), Qt.AlignCenter, "LOGO")
pp.end()
lg.save(logo)

d = pymupdf.open()
pg = d.new_page()
pg.insert_text((72, 90), "Informe de ventas 2026", fontsize=22, fontname="hebo", color=(0.1, 0.2, 0.5))
body = [
    "Este informe resume el desempe\u00f1o comercial del primer trimestre.",
    "Las ventas totales alcanzaron 120 unidades en la regi\u00f3n norte.",
    "Se recomienda reforzar la campa\u00f1a de marketing en el segundo semestre.",
]
for i, t in enumerate(body):
    pg.insert_text((72, 140 + i * 20), t, fontsize=12)
pg.insert_text((72, 250), "Cliente: Juan Perez", fontsize=12)
pg.insert_text((72, 270), "Fecha: 24-12-2026", fontsize=12)
pg.insert_text((72, 560), "Conclusi\u00f3n: resultados dentro de lo esperado.", fontsize=12)
d.new_page()
d.save(src)
d.close()

# ---------------------------------------------------------------- ventana
w = main.MainWindow()
w.resize(1200, 960)
w.zoom = 1.0
w.show()
settle()

# 01 ventana inicial
save(shot(w, [
    (win_rect(w, w.menuBar()), 1),
    (win_rect(w, w.findChild(QToolBar)), 2),
    (win_rect(w, w.centralWidget()).adjusted(4, 4, -4, -4), 3),
    (win_rect(w, w.statusBar()), 4),
]), "01_ventana_inicial.png")

# 02 abrir
save(shot(w, [(tool_rect(w, w.a_open), 1)]), "02_boton_abrir.png")

# 03 PDF abierto
w.ed.open(src)
w.render()
settle()
tb = w.findChild(QToolBar)
save(shot(w, [
    (tool_rect(w, w.a_save), 1),
    (win_rect(w, w.page_box).united(win_rect(w, w.page_total)), 2),
    (tool_rect(w, w.a_zout).united(tool_rect(w, w.a_zin)), 3),
]), "03_pdf_abierto.png")

# 04 seleccionar herramienta Editar línea
w.tool_actions[1].trigger()
settle()
save(shot(w, [(tool_rect(w, w.tool_actions[1]), 1), (win_rect(w, w.statusBar()), 2)]),
     "04_herramienta_editar_linea.png")

# 05 clic sobre la línea
line_y = 140 + 20
click = page_pt(w, 200, 140 - 4)
save(shot(w, [(click, 1)]), "05_clic_sobre_linea.png")

# 06 diálogo editar línea
info = w.ed.find_line(0, pymupdf.Point(200, 136))
dlg = main.TextDialog(w, "Editar línea", info["text"], info["style"])
dialog_shot(dlg, "06_dialogo_editar_linea.png", lambda: [
    (win_rect(dlg, dlg.font_box), 1), (win_rect(dlg, dlg.size_box), 2),
    (win_rect(dlg, dlg.bold).united(win_rect(dlg, dlg.italic)).united(win_rect(dlg, dlg.underline)), 3),
    (win_rect(dlg, dlg.color_btn), 4), (win_rect(dlg, dlg.edit), 5),
])

# 07 resultado editar línea
new_style = TextStyle("Arial", 12, True, False, False, (0.0, 0.0, 0.0))
w.ed.replace_line(0, info, "Este informe resume el desempe\u00f1o de todo el a\u00f1o 2026.", new_style)
w.render()
save(shot(w, [(page_rect(w, pymupdf.Rect(*info["bbox"])), 1)]), "07_resultado_editar_linea.png")

# 08 reemplazar selección: rectángulo
w.tool_actions[2].trigger()
settle()
area = pymupdf.Rect(66, 146, 540, 190)  # cubre las líneas 2 y 3 del párrafo
w.view._start = QPoint(int(area.x0 * w.zoom), int(area.y0 * w.zoom))
w.view._end = QPoint(int(area.x1 * w.zoom), int(area.y1 * w.zoom))
w.view.update()
save(shot(w, [(tool_rect(w, w.tool_actions[2]), 1), (page_rect(w, area), 2)]),
     "08_reemplazar_seleccion_rectangulo.png")
w.view._start = w.view._end = None

# 09 diálogo reemplazar selección
old_text, old_style = w.ed.read_region(0, area)
dlg = main.TextDialog(w, "Reemplazar selección", old_text, old_style or TextStyle())
dialog_shot(dlg, "09_dialogo_reemplazar_seleccion.png", lambda: [(win_rect(dlg, dlg.edit), 1)])

# 10 resultado reemplazar
w.ed.replace_region(0, area,
                    "Las ventas totales alcanzaron 150 unidades en todas las regiones. "
                    "Se recomienda mantener la campa\u00f1a de marketing actual.",
                    TextStyle("Arial", 12, False, True, True, (0.0, 0.3, 0.0)))
w.render()
save(shot(w, [(page_rect(w, area), 1)]), "10_resultado_reemplazar_seleccion.png")

# 11 añadir texto: clic
w.tool_actions[3].trigger()
settle()
pt = pymupdf.Point(72, 330)
save(shot(w, [(tool_rect(w, w.tool_actions[3]), 1), (page_pt(w, pt.x, pt.y), 2)]),
     "11_anadir_texto_clic.png")
dlg = main.TextDialog(w, "Añadir texto", "Aprobado por: Gerencia", TextStyle("Segoe UI", 14, True, False, False, (0.7, 0.0, 0.0)))
dialog_shot(dlg, "12_dialogo_anadir_texto.png", lambda: [(win_rect(dlg, dlg.edit), 1)])
w.ed.add_text(0, pt, "Aprobado por: Gerencia", TextStyle("Segoe UI", 14, True, False, False, (0.7, 0.0, 0.0)))
w.render()
save(shot(w, [(page_rect(w, pymupdf.Rect(72, 330, 300, 352)), 1)]), "13_resultado_anadir_texto.png")

# 14 insertar imagen
w.tool_actions[4].trigger()
settle()
img_area = pymupdf.Rect(340, 330, 520, 450)
w.view._start = QPoint(int(img_area.x0 * w.zoom), int(img_area.y0 * w.zoom))
w.view._end = QPoint(int(img_area.x1 * w.zoom), int(img_area.y1 * w.zoom))
w.view.update()
save(shot(w, [(tool_rect(w, w.tool_actions[4]), 1), (page_rect(w, img_area), 2)]),
     "14_insertar_imagen_area.png")
w.view._start = w.view._end = None
w.ed.add_image(0, img_area, logo)
w.render()
save(shot(w, [(page_rect(w, img_area), 1)]), "15_resultado_insertar_imagen.png")

# 16 rectángulo y resaltado
w.tool_actions[5].trigger()
w.ed.add_rect(0, pymupdf.Rect(66, 240, 300, 278))
w.ed.highlight(0, pymupdf.Rect(72, 548, 330, 566))
w.render()
save(shot(w, [
    (tool_rect(w, w.tool_actions[5]), 1), (tool_rect(w, w.tool_actions[6]), 2),
    (page_rect(w, pymupdf.Rect(66, 240, 300, 278)), 3),
    (page_rect(w, pymupdf.Rect(72, 548, 330, 566)), 4),
]), "16_rectangulo_y_resaltado.png")

# 17 menú Página
for act in w.menuBar().actions():
    if act.text() == "Página":
        menu = act.menu()
        w.menuBar().setActiveAction(act)
        menu.popup(w.mapToGlobal(win_rect(w, w.menuBar()).bottomLeft()))
        settle()
        save(menu.grab(), "17_menu_pagina.png")
        menu.close()
settle()

# 18 deshacer
save(shot(w, [(tool_rect(w, w.a_undo), 1)]), "18_boton_deshacer.png")

# 19 Acerca de
def grab_about():
    m = QApplication.activeModalWidget()
    if m:
        save(m.grab(), "19_acerca_de.png")
        m.close()


QTimer.singleShot(600, grab_about)
w.show_about()

w.ed.modified = False
w.close()
print("Capturas en", OUT)
