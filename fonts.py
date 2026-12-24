"""Localiza archivos de fuente instalados en el sistema (Windows) para incrustarlos en el PDF."""
from __future__ import annotations

import os
import re

_cache: dict[str, str] | None = None
_SUFFIX = re.compile(r"\s*\((TrueType|OpenType|All res|VGA res)\)\s*$", re.I)

_STYLE_SUFFIXES = {
    (True, True): ["bold italic", "bold oblique", "bolditalic"],
    (True, False): ["bold"],
    (False, True): ["italic", "oblique"],
    (False, False): ["", "regular"],
}


def _installed() -> dict[str, str]:
    global _cache
    if _cache is not None:
        return _cache
    fonts: dict[str, str] = {}
    try:
        import winreg

        fonts_dir = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
        for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                key = winreg.OpenKey(hive, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts")
            except OSError:
                continue
            with key:
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                    except OSError:
                        break
                    i += 1
                    path = value if os.path.isabs(value) else os.path.join(fonts_dir, value)
                    if os.path.isfile(path) and path.lower().endswith((".ttf", ".otf", ".ttc")):
                        fonts[_SUFFIX.sub("", name).strip().lower()] = path
    except ImportError:
        pass  # no es Windows: se usarán las fuentes base del PDF
    _cache = fonts
    return fonts


def resolve_font_file(family: str, bold: bool, italic: bool) -> str | None:
    """Ruta del archivo de fuente para familia+estilo, o None si no está instalada."""
    fonts = _installed()
    fam = family.strip().lower()
    # primero el estilo exacto; si no existe, se degrada (negrita+cursiva -> negrita -> cursiva -> normal)
    for b, i in ((bold, italic), (bold, False), (False, italic), (False, False)):
        for suffix in _STYLE_SUFFIXES[(b, i)]:
            path = fonts.get(f"{fam} {suffix}".strip())
            if path:
                return path
    return None


def base14_for(family: str, bold: bool, italic: bool) -> str:
    """Fuente base-14 del PDF más parecida cuando no hay archivo de fuente."""
    f = family.lower()
    if any(k in f for k in ("courier", "consolas", "mono", "lucida console")):
        group = ("cour", "cobo", "coit", "cobi")
    elif any(k in f for k in ("times", "serif", "georgia", "cambria", "garamond", "book", "palatino")) \
            and "sans" not in f:
        group = ("tiro", "tibo", "tiit", "tibi")
    else:
        group = ("helv", "hebo", "heit", "hebi")
    return group[(1 if bold else 0) + (2 if italic else 0)]
