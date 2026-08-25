"""
Supersampled Pillow rasterizer for guitar fretboard diagrams.
"""

from typing import Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from .chords_db import resolve_guitar_chord


def render_chord_image(
    chord_name: str,
    target_w: int = 340,
    target_h: int = 420,
    show_card: bool = False
) -> Image.Image:
    """
    Renders an antialiased RGBA PIL Image of the guitar chord diagram using 2x supersampling.
    """
    scale = 2
    w = target_w * scale
    h = target_h * scale

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    data = resolve_guitar_chord(chord_name)
    frets = data["frets"]
    barre = data.get("barre")

    # Font setup
    def get_font(size: int, bold: bool = True):
        font_candidates = [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "segoeuib.ttf",
            "arialbd.ttf",
            "HelveticaBold.ttf",
            "DejaVuSans-Bold.ttf",
            "Arial.ttf"
        ] if bold else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "segoeui.ttf",
            "arial.ttf",
            "Helvetica.ttf"
        ]
        for fn in font_candidates:
            try:
                return ImageFont.truetype(fn, size)
            except Exception:
                pass
        return ImageFont.load_default()

    font_title = get_font(int(46 * scale), bold=True)
    font_fret = get_font(int(18 * scale), bold=True)

    # Card background (optional)
    if show_card:
        card_margin = int(8 * scale)
        card_rect = [card_margin, card_margin, w - card_margin, h - card_margin]
        card_fill = (15, 23, 42, 205)
        card_border = (255, 255, 255, 60)
        draw.rounded_rectangle(card_rect, radius=int(28 * scale), fill=card_fill, outline=card_border, width=int(2.5 * scale))

    # Header: Chord Title
    disp_name = data["name"]
    bbox = draw.textbbox((0, 0), disp_name, font=font_title)
    tw = bbox[2] - bbox[0]
    tx = (w - tw) // 2
    ty = int(14 * scale)

    # Drop shadow
    draw.text((tx + 2, ty + 2), disp_name, font=font_title, fill=(0, 0, 0, 180))
    draw.text((tx, ty), disp_name, font=font_title, fill=(255, 255, 255, 255))

    # Grid Dimensions
    grid_left = int(65 * scale)
    grid_right = w - int(65 * scale)
    grid_top = int(105 * scale)
    grid_bottom = h - int(55 * scale)

    num_strings = 6
    num_frets = 5

    string_spacing = (grid_right - grid_left) / (num_strings - 1)
    fret_spacing = (grid_bottom - grid_top) / num_frets

    # Determine starting fret
    positive_frets = [f for f in frets if f > 0]
    min_fret = min(positive_frets) if positive_frets else 1
    max_fret = max(positive_frets) if positive_frets else 1

    if max_fret <= 4:
        start_fret = 1
    else:
        start_fret = min_fret

    # Draw Nut or Start Fret
    if start_fret == 1:
        nut_h = int(7 * scale)
        draw.line([(grid_left - 2, grid_top), (grid_right + 2, grid_top)], fill=(255, 255, 255, 255), width=nut_h)
    else:
        draw.line([(grid_left, grid_top), (grid_right, grid_top)], fill=(148, 163, 184, 255), width=int(2 * scale))
        fret_label = f"{start_fret}fr"
        fbbox = draw.textbbox((0, 0), fret_label, font=font_fret)
        flw = fbbox[2] - fbbox[0]
        flh = fbbox[3] - fbbox[1]
        flx = grid_left - flw - int(10 * scale)
        fly = int(grid_top + (fret_spacing - flh) / 2)
        draw.text((flx, fly), fret_label, font=font_fret, fill=(226, 232, 240, 255))

    # Frets Horizontal Lines
    for i in range(1, num_frets + 1):
        fy = int(grid_top + i * fret_spacing)
        draw.line([(grid_left, fy), (grid_right, fy)], fill=(100, 116, 139, 255), width=int(2 * scale))

    # Strings Vertical Lines
    for i in range(num_strings):
        sx = int(grid_left + i * string_spacing)
        sw = max(1, int((3.0 - (i * 0.35)) * scale))
        draw.line([(sx, grid_top), (sx, grid_bottom)], fill=(203, 213, 225, 255), width=sw)

    # Nut Markers: 'X' for muted, 'O' for open
    marker_y = grid_top - int(20 * scale)
    for i, fret_val in enumerate(frets):
        sx = int(grid_left + i * string_spacing)
        if fret_val == -1:
            xr = int(7 * scale)
            draw.line([(sx - xr, marker_y - xr), (sx + xr, marker_y + xr)], fill=(239, 68, 68, 255), width=int(2.5 * scale))
            draw.line([(sx - xr, marker_y + xr), (sx + xr, marker_y - xr)], fill=(239, 68, 68, 255), width=int(2.5 * scale))
        elif fret_val == 0:
            orad = int(7 * scale)
            draw.ellipse([sx - orad, marker_y - orad, sx + orad, marker_y + orad], outline=(56, 189, 248, 255), width=int(2.5 * scale))

    # Barre Capsule
    if barre:
        bfret = barre["fret"]
        if start_fret <= bfret <= start_fret + num_frets - 1:
            rel_fret = bfret - start_fret + 1
            cy = int(grid_top + (rel_fret - 0.5) * fret_spacing)
            s_from = barre["from"]
            s_to = barre["to"]
            str_idx_1 = 6 - s_to
            str_idx_2 = 6 - s_from
            x1 = int(grid_left + str_idx_1 * string_spacing)
            x2 = int(grid_left + str_idx_2 * string_spacing)
            bx_left = min(x1, x2)
            bx_right = max(x1, x2)
            bar_h = int(12 * scale)
            draw.rounded_rectangle(
                [bx_left - int(10 * scale), cy - bar_h, bx_right + int(10 * scale), cy + bar_h],
                radius=bar_h,
                fill=(226, 232, 240, 255),
                outline=(255, 255, 255, 255),
                width=int(2 * scale)
            )

    # Finger Dots
    for i, fret_val in enumerate(frets):
        if fret_val > 0:
            if start_fret <= fret_val <= start_fret + num_frets - 1:
                rel_fret = fret_val - start_fret + 1
                cx = int(grid_left + i * string_spacing)
                cy = int(grid_top + (rel_fret - 0.5) * fret_spacing)
                dot_r = int(12 * scale)

                # Outer Glow Ring
                glow_r = dot_r + int(3 * scale)
                draw.ellipse([cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r], outline=(255, 255, 255, 90), width=int(1.5 * scale))

                # Dot Body
                draw.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=int(1.8 * scale))

                # Metallic shine highlight
                hl_r = int(4 * scale)
                draw.ellipse([cx - hl_r - 2, cy - hl_r - 2, cx - 1, cy - 1], fill=(255, 255, 255, 200))

    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)
