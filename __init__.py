"""
Chord Engine: High-performance vector SVG and animated video chord overlay generator.
Supports Guitar fretboard charts and radiant animated Piano keyboards.
"""

from .video.generator import generate_chord_video
from .guitar.svg_renderer import generate_chord_svg
from .guitar.rasterizer import render_chord_image
from .piano.svg_renderer import generate_piano_svg
from .piano.rasterizer import render_piano_image
from .core.parser import load_chord_timeline, get_chord_at_time, get_chord_segment_info
from .core.positioning import calculate_chord_box_coordinates, create_background, POSITION_OPTIONS

__version__ = "1.0.0"

__all__ = [
    "generate_chord_video",
    "generate_chord_svg",
    "render_chord_image",
    "generate_piano_svg",
    "render_piano_image",
    "load_chord_timeline",
    "get_chord_at_time",
    "get_chord_segment_info",
    "calculate_chord_box_coordinates",
    "create_background",
    "POSITION_OPTIONS",
]
