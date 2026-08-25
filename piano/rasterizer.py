"""
High-res Pillow rasterizer for piano keyboards with dynamic animated streaming light beams and neon bloom.
"""

import math
from typing import Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from .theory import get_piano_chord_data


def render_piano_image(
    chord_name: str,
    target_w: int = 680,
    target_h: int = 330,
    show_card: bool = False,
    current_time: float = 0.0,
    chord_age: float = 1.0
) -> Image.Image:
    """
    Renders an antialiased RGBA PIL Image of the piano keyboard with animated radiating light beams:
    - Clean rectangular illuminated keys (NO circular badges)
    - Spacious, bold chord title and high-contrast notes subtitle
    - Animated streaming light beams shooting upwards with wave ripple and floating energy sparks
    - Soft Gaussian neon bloom glow layer
    """
    scale = 2
    w = target_w * scale
    h = target_h * scale

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)

    beams_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    beams_draw = ImageDraw.Draw(beams_layer)

    data = get_piano_chord_data(chord_name)
    pitches = data["pitches"]
    bass_pitch = data["bass_pitch"]

    white_pitches = [0, 2, 4, 5, 7, 9, 11, 0, 2, 4, 5, 7, 9, 11]
    black_key_specs = [
        (1, 0), (3, 1), (6, 3), (8, 4), (10, 5),
        (1, 7), (3, 8), (6, 10), (8, 11), (10, 12)
    ]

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

    font_title = get_font(int(52 * scale), bold=True)
    font_sub = get_font(int(22 * scale), bold=True)

    if show_card:
        card_margin = int(8 * scale)
        card_rect = [card_margin, card_margin, w - card_margin, h - card_margin]
        draw.rounded_rectangle(card_rect, radius=int(28 * scale), fill=(15, 23, 42, 205), outline=(255, 255, 255, 60), width=int(2.5 * scale))

    kw = int(40 * scale)
    kh = int(126 * scale)
    bw = int(24 * scale)
    bh = int(78 * scale)
    total_w = 14 * kw
    sx = (w - total_w) // 2
    sy = int(145 * scale)
    beam_h = int(58 * scale)

    # Dynamic animation calculations
    strike_surge = (1.0 + 0.5 * max(0.0, 1.0 - chord_age / 0.32)) if 0.0 <= chord_age else 1.0
    pulse_factor = (1.0 + 0.18 * math.sin(current_time * 8.0)) * strike_surge

    # =========================================================================
    # 0. DYNAMIC ANIMATED RADIATING LIGHT BEAMS (Rays shooting & streaming upward)
    # =========================================================================
    for idx, pitch in enumerate(white_pitches):
        if pitch in pitches:
            kx = sx + idx * kw
            is_bass = (pitch == bass_pitch)
            base_col = (251, 191, 36) if is_bass else (56, 189, 248)
            cur_beam_h = int(beam_h * pulse_factor)
            wave_offset = (current_time * 90.0) % 20.0

            for step in range(cur_beam_h):
                ratio = step / cur_beam_h
                shimmer = 0.85 + 0.15 * math.sin((step + wave_offset) * 0.4)
                alpha = int(175 * ((1.0 - ratio) ** 1.6) * shimmer)
                y_pos = sy - step
                spread = int(step * 0.22)
                beams_draw.line(
                    [(kx - spread, y_pos), (kx + kw - int(1.5 * scale) + spread, y_pos)],
                    fill=(base_col[0], base_col[1], base_col[2], alpha),
                    width=int(2 * scale)
                )

            # Ascending glowing energy particles
            for p_idx in range(3):
                p_progress = ((current_time * 1.6) + (p_idx * 0.33) + (idx * 0.2)) % 1.0
                py = sy - int(p_progress * cur_beam_h * 0.95)
                px = kx + int(kw * (0.2 + 0.6 * math.sin(p_idx * 2.5 + current_time * 3.0)))
                p_alpha = int(220 * (1.0 - p_progress) * math.sin(p_progress * math.pi))
                pr = int((2.5 + 1.5 * (1.0 - p_progress)) * scale)
                beams_draw.ellipse(
                    [px - pr, py - pr, px + pr, py + pr],
                    fill=(255, 255, 255, p_alpha)
                )

    for pitch, left_white_idx in black_key_specs:
        if pitch in pitches:
            bx = sx + (left_white_idx + 1) * kw - bw // 2
            is_bass = (pitch == bass_pitch)
            base_col = (251, 191, 36) if is_bass else (232, 121, 249)
            cur_beam_h = int((beam_h + int(14 * scale)) * pulse_factor)
            wave_offset = (current_time * 100.0) % 20.0

            for step in range(cur_beam_h):
                ratio = step / cur_beam_h
                shimmer = 0.85 + 0.15 * math.sin((step + wave_offset) * 0.4)
                alpha = int(185 * ((1.0 - ratio) ** 1.6) * shimmer)
                y_pos = sy - step
                spread = int(step * 0.18)
                beams_draw.line(
                    [(bx - spread, y_pos), (bx + bw + spread, y_pos)],
                    fill=(base_col[0], base_col[1], base_col[2], alpha),
                    width=int(2 * scale)
                )

            # Ascending glowing energy particles
            for p_idx in range(3):
                p_progress = ((current_time * 1.8) + (p_idx * 0.33) + (left_white_idx * 0.2)) % 1.0
                py = sy - int(p_progress * cur_beam_h * 0.95)
                px = bx + int(bw * (0.2 + 0.6 * math.sin(p_idx * 2.0 + current_time * 3.5)))
                p_alpha = int(230 * (1.0 - p_progress) * math.sin(p_progress * math.pi))
                pr = int((2.5 + 1.5 * (1.0 - p_progress)) * scale)
                beams_draw.ellipse(
                    [px - pr, py - pr, px + pr, py + pr],
                    fill=(255, 255, 255, p_alpha)
                )

    # =========================================================================
    # HEADER: PROMINENT, BOLD, CRYSTAL-CLEAR CHORD TITLE & NOTES SUBTITLE
    # =========================================================================
    disp_name = data["name"]
    bbox = draw.textbbox((0, 0), disp_name, font=font_title)
    tw = bbox[2] - bbox[0]
    tx = (w - tw) // 2
    ty = int(18 * scale)

    for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2)]:
        draw.text((tx + ox, ty + oy), disp_name, font=font_title, fill=(0, 0, 0, 220))
    draw.text((tx, ty), disp_name, font=font_title, fill=(255, 255, 255, 255))

    if data["notes_str"]:
        sub_str = data["notes_str"]
        sbbox = draw.textbbox((0, 0), sub_str, font=font_sub)
        stw = sbbox[2] - sbbox[0]
        stx = (w - stw) // 2
        sty = int(76 * scale)
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            draw.text((stx + ox, sty + oy), sub_str, font=font_sub, fill=(0, 0, 0, 200))
        draw.text((stx, sty), sub_str, font=font_sub, fill=(56, 189, 248, 255))

    # =========================================================================
    # 1. DRAW WHITE KEYS (CLEAN FULL ILLUMINATION + BLOOM GLOW)
    # =========================================================================
    for idx, pitch in enumerate(white_pitches):
        kx = sx + idx * kw
        is_active = pitch in pitches
        is_bass = (pitch == bass_pitch)

        if is_active:
            fill_col = (245, 158, 11, 255) if is_bass else (2, 132, 199, 255)
            border_col = (255, 255, 255, 255)
            glow_alpha = int(190 * min(1.3, strike_surge))
            glow_col = (251, 191, 36, min(255, glow_alpha)) if is_bass else (56, 189, 248, min(255, glow_alpha))
            glow_draw.rounded_rectangle(
                [kx - int(6 * scale), sy - int(6 * scale), kx + kw + int(6 * scale), sy + kh + int(6 * scale)],
                radius=int(10 * scale),
                fill=glow_col
            )
        else:
            fill_col = (241, 245, 249, 255)
            border_col = (51, 65, 85, 255)

        draw.rounded_rectangle(
            [kx, sy, kx + kw - int(1.5 * scale), sy + kh],
            radius=int(6 * scale),
            fill=fill_col,
            outline=border_col,
            width=int(2.0 * scale) if is_active else int(1.2 * scale)
        )

        if is_active:
            draw.rounded_rectangle(
                [kx + int(3 * scale), sy + int(3 * scale), kx + kw - int(5 * scale), sy + int(42 * scale)],
                radius=int(3 * scale),
                fill=(255, 255, 255, 140)
            )

    # =========================================================================
    # 2. DRAW BLACK KEYS (CLEAN FULL ILLUMINATION + BLOOM GLOW)
    # =========================================================================
    for pitch, left_white_idx in black_key_specs:
        bx = sx + (left_white_idx + 1) * kw - bw // 2
        is_active = pitch in pitches
        is_bass = (pitch == bass_pitch)

        if is_active:
            fill_col = (245, 158, 11, 255) if is_bass else (168, 85, 247, 255)
            border_col = (255, 255, 255, 255)
            glow_alpha = int(190 * min(1.3, strike_surge))
            glow_col = (251, 191, 36, min(255, glow_alpha)) if is_bass else (232, 121, 249, min(255, glow_alpha))
            glow_draw.rounded_rectangle(
                [bx - int(6 * scale), sy - int(6 * scale), bx + bw + int(6 * scale), sy + bh + int(6 * scale)],
                radius=int(8 * scale),
                fill=glow_col
            )
        else:
            fill_col = (15, 23, 42, 255)
            border_col = (51, 65, 85, 255)

        draw.rounded_rectangle(
            [bx, sy, bx + bw, sy + bh],
            radius=int(4 * scale),
            fill=fill_col,
            outline=border_col,
            width=int(2.0 * scale) if is_active else int(1.2 * scale)
        )

        if is_active:
            draw.rounded_rectangle(
                [bx + int(2 * scale), sy + int(2 * scale), bx + bw - int(2 * scale), sy + int(26 * scale)],
                radius=int(2 * scale),
                fill=(255, 255, 255, 140)
            )

    # Composite layers: Blurred Glow -> Animated Beams -> Sharp Keyboard
    blurred_glow = glow_layer.filter(ImageFilter.GaussianBlur(radius=int(12 * scale)))
    final_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    final_img.alpha_composite(blurred_glow)
    final_img.alpha_composite(beams_layer)
    final_img.alpha_composite(img)

    return final_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
