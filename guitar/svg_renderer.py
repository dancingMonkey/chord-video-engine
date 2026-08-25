"""
Pure vector SVG generation for 6-string guitar chord diagrams.
"""

from typing import Dict, Any, Optional
from .chords_db import resolve_guitar_chord


def generate_chord_svg(
    chord_name: str,
    width: int = 340,
    height: int = 420,
    show_card: bool = False
) -> str:
    """
    Generates a pure vector SVG string for a guitar chord diagram:
    - Bold chord name
    - Nut markers: 'X' for muted strings, 'O' for open strings
    - Nut bar or starting fret indicator (e.g. '3fr')
    - 6 vertical strings, 5 fret grid lines
    - Barre chord capsules
    - Anti-aliased white finger dots
    """
    data = resolve_guitar_chord(chord_name)
    frets = data["frets"]
    barre = data.get("barre")

    # Determine starting fret window
    positive_frets = [f for f in frets if f > 0]
    min_fret = min(positive_frets) if positive_frets else 1
    max_fret = max(positive_frets) if positive_frets else 1

    if max_fret <= 4:
        start_fret = 1
    else:
        start_fret = min_fret

    grid_left = 65
    grid_right = width - 65
    grid_top = 110
    grid_bottom = height - 55

    num_strings = 6
    num_frets = 5

    string_spacing = (grid_right - grid_left) / (num_strings - 1)
    fret_spacing = (grid_bottom - grid_top) / num_frets

    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">')
    svg.append('''
  <defs>
    <filter id="chordGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="rgba(0,0,0,0.85)"/>
    </filter>
    <linearGradient id="dotGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#cbd5e1"/>
    </linearGradient>
    <linearGradient id="barreGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e2e8f0"/>
      <stop offset="100%" stop-color="#94a3b8"/>
    </linearGradient>
  </defs>
''')

    if show_card:
        svg.append(
            f'  <rect x="8" y="8" width="{width-16}" height="{height-16}" rx="24" '
            f'fill="rgba(10, 15, 29, 0.78)" stroke="rgba(255, 255, 255, 0.18)" stroke-width="1.5" '
            f'filter="url(#chordGlow)"/>'
        )

    # Chord Title
    svg.append(
        f'  <text x="{width/2}" y="56" text-anchor="middle" '
        f'fill="#ffffff" font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif" '
        f'font-size="40" font-weight="900" letter-spacing="1">{data["name"]}</text>'
    )

    # Nut Line or Starting Fret Label
    if start_fret == 1:
        svg.append(
            f'  <line x1="{grid_left}" y1="{grid_top}" x2="{grid_right}" y2="{grid_top}" '
            f'stroke="#ffffff" stroke-width="7" stroke-linecap="round"/>'
        )
    else:
        svg.append(
            f'  <line x1="{grid_left}" y1="{grid_top}" x2="{grid_right}" y2="{grid_top}" '
            f'stroke="#94a3b8" stroke-width="2"/>'
        )
        svg.append(
            f'  <text x="{grid_left - 18}" y="{grid_top + fret_spacing * 0.75}" text-anchor="middle" '
            f'fill="#e2e8f0" font-family="system-ui, sans-serif" font-size="18" font-weight="bold">{start_fret}fr</text>'
        )

    # Fretboard Horizontal Frets
    for i in range(1, num_frets + 1):
        fy = grid_top + i * fret_spacing
        svg.append(
            f'  <line x1="{grid_left}" y1="{fy}" x2="{grid_right}" y2="{fy}" '
            f'stroke="#64748b" stroke-width="2"/>'
        )

    # Fretboard Vertical Strings
    for i in range(num_strings):
        sx = grid_left + i * string_spacing
        sw = 2.8 - (i * 0.3)
        svg.append(
            f'  <line x1="{sx}" y1="{grid_top}" x2="{sx}" y2="{grid_bottom}" '
            f'stroke="#cbd5e1" stroke-width="{sw:.1f}"/>'
        )

    # Nut Markers: 'X' for muted, 'O' for open
    marker_y = grid_top - 20
    for i, fret_val in enumerate(frets):
        sx = grid_left + i * string_spacing
        if fret_val == -1:
            r = 7
            svg.append(
                f'  <line x1="{sx-r}" y1="{marker_y-r}" x2="{sx+r}" y2="{marker_y+r}" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round"/>'
            )
            svg.append(
                f'  <line x1="{sx-r}" y1="{marker_y+r}" x2="{sx+r}" y2="{marker_y-r}" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round"/>'
            )
        elif fret_val == 0:
            svg.append(
                f'  <circle cx="{sx}" cy="{marker_y}" r="6.5" fill="none" stroke="#38bdf8" stroke-width="2.5"/>'
            )

    # Barre Capsule
    if barre:
        bfret = barre["fret"]
        if start_fret <= bfret <= start_fret + num_frets - 1:
            rel_fret = bfret - start_fret + 1
            cy = grid_top + (rel_fret - 0.5) * fret_spacing
            s_from = barre["from"]
            s_to = barre["to"]
            str_idx_1 = 6 - s_to
            str_idx_2 = 6 - s_from
            x1 = grid_left + str_idx_1 * string_spacing
            x2 = grid_left + str_idx_2 * string_spacing
            bx_left = min(x1, x2)
            bx_right = max(x1, x2)
            bw = bx_right - bx_left
            svg.append(
                f'  <rect x="{bx_left-10}" y="{cy-10}" width="{bw+20}" height="20" rx="10" '
                f'fill="url(#barreGrad)" stroke="#ffffff" stroke-width="1.5" filter="url(#chordGlow)"/>'
            )

    # Finger Dots
    for i, fret_val in enumerate(frets):
        if fret_val > 0:
            if start_fret <= fret_val <= start_fret + num_frets - 1:
                rel_fret = fret_val - start_fret + 1
                cx = grid_left + i * string_spacing
                cy = grid_top + (rel_fret - 0.5) * fret_spacing
                svg.append(
                    f'  <circle cx="{cx}" cy="{cy}" r="11" fill="url(#dotGrad)" stroke="#ffffff" stroke-width="1.8" filter="url(#chordGlow)"/>'
                )

    svg.append('</svg>')
    return '\n'.join(svg)
