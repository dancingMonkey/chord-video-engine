"""
Piano module: music theory pitch analysis, vector SVG generation, and animated radiant keyboard rasterization.
"""

from .theory import get_piano_chord_data, ROOT_PITCH_MAP, PITCH_NAMES_SHARP, PITCH_NAMES_FLAT
from .svg_renderer import generate_piano_svg
from .rasterizer import render_piano_image

__all__ = [
    "get_piano_chord_data",
    "ROOT_PITCH_MAP",
    "PITCH_NAMES_SHARP",
    "PITCH_NAMES_FLAT",
    "generate_piano_svg",
    "render_piano_image",
]
