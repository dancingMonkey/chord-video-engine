"""
Guitar module: chord databases, CAGED transposition, vector SVG generation, and rasterization.
"""

from .chords_db import GUITAR_CHORD_DB, resolve_guitar_chord
from .svg_renderer import generate_chord_svg
from .rasterizer import render_chord_image

__all__ = [
    "GUITAR_CHORD_DB",
    "resolve_guitar_chord",
    "generate_chord_svg",
    "render_chord_image",
]
