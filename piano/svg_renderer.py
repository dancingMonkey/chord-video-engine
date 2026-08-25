"""
Pure vector SVG generator for 2-octave piano keyboard charts.
"""

from .theory import get_piano_chord_data, PITCH_NAMES_SHARP


def generate_piano_svg(
    chord_name: str,
    width: int = 680,
    height: int = 330,
    show_card: bool = False
) -> str:
    """
    Generates a clean vector SVG Piano keyboard chart:
    - No distracting inner circles on keys
    - Prominent bold chord header with spacious vertical breathing room
    - Radiant vertical light beams shooting upward from active keys
    - Clean glowing key illumination with soft neon aura
    """
    data = get_piano_chord_data(chord_name)
    pitches = data["pitches"]
    bass_pitch = data["bass_pitch"]

    white_pitches = [0, 2, 4, 5, 7, 9, 11, 0, 2, 4, 5, 7, 9, 11]
    black_key_specs = [
        (1, 0), (3, 1), (6, 3), (8, 4), (10, 5),
        (1, 7), (3, 8), (6, 10), (8, 11), (10, 12)
    ]

    kw = 40
    kh = 126
    bw = 24
    bh = 78
    total_w = 14 * kw
    sx = (width - total_w) // 2
    sy = 140
    beam_h = 55

    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">')
    svg.append('''
  <defs>
    <!-- Gradients for Keys -->
    <linearGradient id="pianoKeyWhite" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#e2e8f0"/>
    </linearGradient>
    <linearGradient id="pianoActiveCyan" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#e0f2fe"/>
      <stop offset="25%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#0284c7"/>
    </linearGradient>
    <linearGradient id="pianoActivePurple" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fae8ff"/>
      <stop offset="25%" stop-color="#e879f9"/>
      <stop offset="100%" stop-color="#a855f7"/>
    </linearGradient>
    <linearGradient id="pianoActiveAmber" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fef08a"/>
      <stop offset="25%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#d97706"/>
    </linearGradient>

    <!-- Radiating Vertical Beams -->
    <linearGradient id="beamCyan" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="rgba(56, 189, 248, 0.85)"/>
      <stop offset="40%" stop-color="rgba(2, 132, 199, 0.45)"/>
      <stop offset="100%" stop-color="rgba(2, 132, 199, 0)"/>
    </linearGradient>
    <linearGradient id="beamPurple" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="rgba(232, 121, 249, 0.85)"/>
      <stop offset="40%" stop-color="rgba(168, 85, 247, 0.45)"/>
      <stop offset="100%" stop-color="rgba(168, 85, 247, 0)"/>
    </linearGradient>
    <linearGradient id="beamAmber" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="rgba(251, 191, 36, 0.85)"/>
      <stop offset="40%" stop-color="rgba(217, 119, 6, 0.45)"/>
      <stop offset="100%" stop-color="rgba(217, 119, 6, 0)"/>
    </linearGradient>

    <!-- Glowing Filters -->
    <filter id="pianoGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="radiantBloom" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="8" result="bloom"/>
      <feMerge>
        <feMergeNode in="bloom"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
''')

    if show_card:
        svg.append(
            f'  <rect x="8" y="8" width="{width-16}" height="{height-16}" rx="24" '
            f'fill="rgba(10, 15, 29, 0.78)" stroke="rgba(255, 255, 255, 0.18)" stroke-width="1.5" '
            f'filter="url(#pianoGlow)"/>'
        )

    # 0. Render Radiating Vertical Light Beams Shooting Upwards
    for idx, pitch in enumerate(white_pitches):
        if pitch in pitches:
            kx = sx + idx * kw
            is_bass = (pitch == bass_pitch)
            beam_fill = "url(#beamAmber)" if is_bass else "url(#beamCyan)"
            svg.append(
                f'  <polygon points="{kx},{sy} {kx+kw-1},{sy} {kx+kw+5},{sy-beam_h} {kx-6},{sy-beam_h}" '
                f'fill="{beam_fill}"/>'
            )

    for pitch, left_white_idx in black_key_specs:
        if pitch in pitches:
            bx = sx + (left_white_idx + 1) * kw - bw // 2
            is_bass = (pitch == bass_pitch)
            beam_fill = "url(#beamAmber)" if is_bass else "url(#beamPurple)"
            svg.append(
                f'  <polygon points="{bx},{sy} {bx+bw},{sy} {bx+bw+4},{sy-beam_h-12} {bx-4},{sy-beam_h-12}" '
                f'fill="{beam_fill}"/>'
            )

    # Header: Big Bold Chord Title & Crystal Clear Notes Subtitle
    svg.append(
        f'  <text x="{width/2}" y="52" text-anchor="middle" '
        f'fill="#ffffff" font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif" '
        f'font-size="46" font-weight="900" letter-spacing="1">{data["name"]}</text>'
    )
    if data["notes_str"]:
        svg.append(
            f'  <text x="{width/2}" y="88" text-anchor="middle" '
            f'fill="#38bdf8" font-family="monospace, Consolas, Courier" '
            f'font-size="20" font-weight="bold" letter-spacing="0.5">{data["notes_str"]}</text>'
        )

    # 1. Draw White Keys (Clean, no inner circles)
    for idx, pitch in enumerate(white_pitches):
        kx = sx + idx * kw
        is_active = pitch in pitches
        is_bass = (pitch == bass_pitch)

        if is_active:
            fill_url = "url(#pianoActiveAmber)" if is_bass else "url(#pianoActiveCyan)"
            stroke_col = "#ffffff"
            filter_attr = 'filter="url(#radiantBloom)"'
            stroke_w = "1.8"
        else:
            fill_url = "url(#pianoKeyWhite)"
            stroke_col = "#334155"
            filter_attr = ''
            stroke_w = "1.2"

        svg.append(
            f'  <rect x="{kx}" y="{sy}" width="{kw-1.5}" height="{kh}" rx="6" '
            f'fill="{fill_url}" stroke="{stroke_col}" stroke-width="{stroke_w}" {filter_attr}/>'
        )

    # 2. Draw Black Keys (Rendered on top of white keys)
    for pitch, left_white_idx in black_key_specs:
        bx = sx + (left_white_idx + 1) * kw - bw // 2
        is_active = pitch in pitches
        is_bass = (pitch == bass_pitch)

        if is_active:
            fill_url = "url(#pianoActiveAmber)" if is_bass else "url(#pianoActivePurple)"
            stroke_col = "#ffffff"
            filter_attr = 'filter="url(#radiantBloom)"'
            stroke_w = "1.8"
        else:
            fill_url = "#0f172a"
            stroke_col = "#334155"
            filter_attr = 'filter="url(#pianoGlow)"'
            stroke_w = "1.2"

        svg.append(
            f'  <rect x="{bx}" y="{sy}" width="{bw}" height="{bh}" rx="4" '
            f'fill="{fill_url}" stroke="{stroke_col}" stroke-width="{stroke_w}" {filter_attr}/>'
        )

    svg.append('</svg>')
    return '\n'.join(svg)
