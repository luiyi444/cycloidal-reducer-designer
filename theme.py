"""Design tokens and font resolution for the Clay/80s interface.

Single source of the colors from DESIGN.md; the family names resolve once
per process: "Libre Baskerville" when installed, Georgia otherwise, and
Consolas for numbers (Courier New as the fallback). A headless import
never touches a display: family detection only runs when a root window
can exist, and degrades to the fallbacks quietly.
"""
from __future__ import annotations

# Clay palette (DESIGN.md, section Color)
COLORS = {
    "primary": "#9b6f58",
    "primary_strong": "#5f4639",
    "primary_soft": "#e8ccb8",
    "surface": "#fff5e8",
    "surface_muted": "#f3dfcc",
    "text": "#3f2f2a",
    "border": "#7c5d4c",
    "success": "#16A34A",
    "warning": "#D97706",
    "danger": "#DC2626",
    # ink for the schematic's grid paper, and the card offset shadow
    "canvas_ink": "#8a7666",
    "shadow": "#5e463f",
    # near-white for entry fields, so numbers read on the warm surface
    "field": "#fffdf9",
}

_SERIF_CANDIDATES = ("Libre Baskerville", "Georgia")
_MONO_CANDIDATES = ("Consolas", "Courier New")

SERIF_FAMILY = _SERIF_CANDIDATES[-1]
MONO_FAMILY = _MONO_CANDIDATES[-1]


def resolve_font_family(candidates, available):
    """First candidate present in `available`, else the last candidate."""
    for name in candidates:
        if name in available:
            return name
    return candidates[-1]


def _detect_families():
    """Resolve real installed families once, best effort and headless-safe."""
    try:
        import tkinter as tk
        from tkinter import font as tkfont
        root = tk.Tk()
        root.withdraw()
        try:
            available = set(tkfont.families(root))
            serif = resolve_font_family(_SERIF_CANDIDATES, available)
            mono = resolve_font_family(_MONO_CANDIDATES, available)
            return serif, mono
        finally:
            root.destroy()
    except Exception:
        return _SERIF_CANDIDATES[-1], _MONO_CANDIDATES[-1]


def init_fonts():
    """Resolve SERIF_FAMILY/MONO_FAMILY from the installed fonts, once."""
    global SERIF_FAMILY, MONO_FAMILY, _DETECTED
    if _DETECTED:
        return
    SERIF_FAMILY, MONO_FAMILY = _detect_families()
    _DETECTED = True


_DETECTED = False


def serif(size, weight="normal"):
    return (SERIF_FAMILY, size, weight) if weight != "normal" \
        else (SERIF_FAMILY, size)


def mono(size, weight="normal"):
    return (MONO_FAMILY, size, weight) if weight != "normal" \
        else (MONO_FAMILY, size)
