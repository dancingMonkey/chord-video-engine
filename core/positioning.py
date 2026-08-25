"""
Positioning and background canvas creation for video overlay layouts.
"""

from typing import Tuple
from PIL import Image, ImageDraw, ImageFilter

POSITION_OPTIONS = [
    "bottom-center",
    "center-left",
    "center-right",
    "bottom-left",
    "bottom-right",
    "top-center",
    "top-left",
    "top-right",
    "center",
]


def calculate_chord_box_coordinates(
    position: str,
    canvas_w: int,
    canvas_h: int,
    box_w: int,
    box_h: int,
    margin_x: int = 40,
    margin_y: int = 60
) -> Tuple[int, int]:
    """
    Computes top-left (X, Y) coordinates for the chord diagram box given the selected position.
    """
    pos = position.lower().strip()

    # X Positioning
    if "left" in pos:
        x = margin_x
    elif "right" in pos:
        x = canvas_w - box_w - margin_x
    else:
        # Default: Center horizontally
        x = (canvas_w - box_w) // 2

    # Y Positioning
    if "top" in pos:
        y = margin_y
    elif "center" in pos and "bottom" not in pos and "top" not in pos:
        y = (canvas_h - box_h) // 2
    else:
        # Default: Bottom
        y = canvas_h - box_h - margin_y

    # Clamp coordinates to stay completely within frame bounds
    x = max(0, min(x, canvas_w - box_w))
    y = max(0, min(y, canvas_h - box_h))

    return x, y


def create_background(w: int, h: int, mode: str = "black") -> Image.Image:
    """
    Creates a base background image.
    Modes:
      - 'black': Pure #000000 black canvas for seamless 1-click 'Screen' / 'Add' blend mode in video editors.
      - 'green': Pure #00FF00 green canvas for standard Chroma Keying.
      - 'studio': Dark aesthetic acoustic studio background with subtle radial vignette.
    """
    mode = mode.lower().strip()
    if mode == "green":
        return Image.new("RGB", (w, h), (0, 255, 0))
    elif mode == "studio":
        bg = Image.new("RGB", (w, h), (10, 14, 26))
        draw = ImageDraw.Draw(bg)
        # Soft concentric radial vignette gradient
        for i in range(10):
            factor = 1.0 - (i / 10.0)
            r = int(18 + 14 * factor)
            g = int(24 + 18 * factor)
            b = int(42 + 30 * factor)
            radius = int(max(w, h) * 0.8 * factor)
            cx, cy = w // 2, int(h * 0.45)
            draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=(r, g, b), width=int(max(w, h) * 0.03))
        return bg.filter(ImageFilter.GaussianBlur(radius=15))
    else:
        # Default: Pure black for seamless 'Screen' blend mode overlay
        return Image.new("RGB", (w, h), (0, 0, 0))
