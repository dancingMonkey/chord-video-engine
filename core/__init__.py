"""
Core utilities for parsing chord timelines, calculating screen coordinates, and creating video canvases.
"""

from .parser import load_chord_timeline, get_chord_at_time, get_chord_segment_info
from .positioning import calculate_chord_box_coordinates, create_background, POSITION_OPTIONS

__all__ = [
    "load_chord_timeline",
    "get_chord_at_time",
    "get_chord_segment_info",
    "calculate_chord_box_coordinates",
    "create_background",
    "POSITION_OPTIONS",
]
