# 🎵 Chord Video Engine: SVG & Animated Video Overlay Generator

A modular, high-performance Python engine designed for SaaS platforms, music creators, and social video overlays (Reels, TikTok, Shorts). Generates clean vector SVGs and MP4 video overlays for **6-String Guitar Fretboard Diagrams** and **Radiant Animated Piano Keyboards**.

---

## 📑 Table of Contents

1. [Features](#-features)
2. [Architecture & File Structure](#-architecture--file-structure)
3. [Installation & Requirements](#-installation--requirements)
4. [Quick Start (CLI)](#-quick-start-cli)
5. [Interactive Mode](#-interactive-mode)
6. [CLI Command-Line Options](#-cli-command-line-options)
7. [Screen Positioning (9-Point Grid)](#-screen-positioning-9-point-grid)
8. [Background Modes (Black vs. Green Screen)](#-background-modes)
9. [JSON Chord Timeline Format](#-json-chord-timeline-format)
10. [Python Backend API Integration](#-python-backend-api-integration)

---

## ✨ Features

- **Dual Instrument Engine:**
  - 🎸 **Guitar:** 6-string fretboard charts with nut indicators (muted $X$ / open $O$), starting fret labels, barre capsules, and anti-aliased finger dots.
  - 🎹 **Piano:** 2-octave keyboard with clean illuminated neon keys, large bold chord headers, note breakdown subtitles, and **live animated streaming light beams with ascending energy particles**.
- **Universal Music Theory:** Supports all roots, sharps, flats, minor, major, 7th, maj7, dim, dim7, aug, sus2, sus4, 9th, add9, 6th, power chords, and slash/inversion chords (e.g. `D/F#`, `C/E`, `G/B`).
- **SaaS & Creator Ready:**
  - Export standalone pure black (#000000) MP4 overlays ready for 1-click **"Screen" / "Add" blend mode** in CapCut, Premiere Pro, DaVinci Resolve, and InShot.
  - Export green screen (#00FF00) MP4 videos for Chroma Keying.
  - Export standalone pure vector `.svg` files for crisp web rendering.
- **Dynamic 9-Point Positioning:** Snap chord boxes to `bottom-center`, `bottom-left`, `bottom-right`, `center-left`, `center-right`, etc.

---

## 🏗 Architecture & File Structure

The engine is decoupled into focused, modular packages:

```
chord-video-engine/
├── README.md               # Complete user & developer documentation
├── __init__.py             # Top-level exports for Python backends
├── __main__.py             # Executable entrypoint
├── main.py                 # CLI argument parsing & interactive prompts
├── core/
│   ├── parser.py           # Timeline parser (chords.json, song.json, string progressions)
│   └── positioning.py      # 9-point screen layout & background canvas generator
├── guitar/
│   ├── chords_db.py        # 6-string chord database & CAGED / Barre algorithmic fallback
│   ├── svg_renderer.py     # Pure vector SVG generator for guitar fretboards
│   └── rasterizer.py       # High-res Pillow guitar fretboard rasterizer
├── piano/
│   ├── theory.py           # Chromatic pitch theory engine (all chords & slash chords)
│   ├── svg_renderer.py     # Pure vector SVG generator for piano keyboard charts
│   └── rasterizer.py       # Animated radiant streaming light beam renderer
└── video/
    └── generator.py        # imageio-ffmpeg H.264 compositor & video rendering pipeline
```

---

## 📦 Installation & Requirements

Ensure you have Python 3.9+ and required dependencies installed:

```powershell
pip install pillow imageio imageio-ffmpeg numpy
```

---

## ⚡ Quick Start (CLI)

Run the engine directly from the workspace:

### 1. Radiant Piano Video Overlay (Black Background)
```powershell
python chord-video-engine/main.py --instrument piano --chords-file midiocrelabs-engine/fixtures/free/chords.json --position bottom-center --output piano_overlay.mp4
```

### 2. Guitar Fretboard Video Overlay (Green Screen)
```powershell
python chord-video-engine/main.py --instrument guitar --chords-file "C, G, Am, F" --mode green --position center-left --output guitar_overlay.mp4
```

### 3. Export Pure Vector SVG Files
```powershell
python chord-video-engine/main.py --instrument piano --chords-file midiocrelabs-engine/fixtures/free/chords.json --export-svg-dir exported_svgs/
```

---

## 💬 Interactive Mode

Running without arguments starts an interactive menu:

```powershell
python chord-video-engine/main.py
```

```
=================================================================
[#]  SVG INSTRUMENT CHORD VIDEO GENERATOR  [#]
=================================================================
Choose Instrument:
  [1] Guitar (Chord Fretboard Diagram) [Default]
  [2] Piano (Glowing 2-Octave Keyboard Diagram)

Enter instrument [1-2] (Press Enter for 'Guitar'): 2

Choose chord box position on video:
  [1] bottom-center [Default]
  [2] center-left
  [3] center-right
  [4] bottom-left
  [5] bottom-right
  [6] top-center
  [7] top-left
  [8] top-right
  [9] center
```

---

## 🛠 CLI Command-Line Options

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--instrument` | `guitar` \| `piano` | `guitar` | Instrument type to display. |
| `--chords-file`, `-c` | `str` | `None` | Path to `chords.json` / `song.json` or comma-separated chord list (`"C, G, Am, F"`). |
| `--position`, `-p` | `str` | `bottom-center` | Placement of chord diagram on video frame. |
| `--mode`, `-m` | `black` \| `green` \| `studio` | `black` | Background canvas mode. |
| `--output`, `-o` | `str` | `chord_overlay.mp4` | Destination MP4 output file. |
| `--duration`, `-d` | `float` | `None` | Max duration limit in seconds. |
| `--width` | `int` | `1080` | Canvas width in pixels (e.g. 1080 for 9:16 vertical). |
| `--height` | `int` | `1920` | Canvas height in pixels (e.g. 1920 for 9:16 vertical). |
| `--fps` | `int` | `30` | Frame rate for output video. |
| `--input-video`, `-i` | `str` | `None` | Base video path to composite chords directly onto. |
| `--export-svg-dir` | `str` | `None` | Export vector `.svg` files for each unique chord to this directory. |

---

## 📍 Screen Positioning (9-Point Grid)

The engine supports 9 layout positions:

| Position Name | Recommended For |
| :--- | :--- |
| `bottom-center` *(Default)* | Standard TikTok / Reels / Shorts overlay (centered above caption area). |
| `bottom-left` | Left corner overlay. |
| `bottom-right` | Right corner overlay. |
| `center-left` | Left sidebar placement (great for guitar tutorials). |
| `center-right` | Right sidebar placement. |
| `top-center` | Header overlay. |
| `top-left` / `top-right` | Corner watermarks / indicators. |
| `center` | Full-screen focus tutorial. |

---

## 🎨 Background Modes

### 1. `black` *(Recommended / Default)*
- Outputs pure `#000000` black background.
- **Workflow:** In CapCut, Premiere Pro, Final Cut, DaVinci Resolve, or InShot:
  1. Place the chord video track above the main video.
  2. Set **Blend Mode** $\rightarrow$ **Screen** (or **Add**).
  3. The black background becomes 100% transparent instantly with glowing neon edges preserved.

### 2. `green`
- Outputs pure `#00FF00` green screen.
- **Workflow:** Use standard Chroma Key effect in any video editing tool.

### 3. `studio`
- Outputs a dark vignette acoustic studio backdrop with a translucent frosted-glass card backing.

---

## 📄 JSON Chord Timeline Format

The engine seamlessly accepts both `chords.json` and `song.json` formats:

```json
{
  "version": 1,
  "segments": [
    {
      "start": 0.38,
      "end": 1.08,
      "chord": "F#"
    },
    {
      "start": 1.08,
      "end": 1.74,
      "chord": "G#m"
    },
    {
      "start": 1.74,
      "end": 2.40,
      "chord": "B"
    }
  ]
}
```

Or a quick chord string:
```powershell
--chords-file "C:0-2, G:2-4, Am:4-6, F:6-8"
```

---

## 🐍 Python Backend API Integration

You can easily import `chord_engine` into your FastAPI / Flask / Celery backend:

```python
from chord_engine import generate_chord_video, generate_piano_svg, generate_chord_svg

# 1. Generate Video Overlay
output_video_path = generate_chord_video(
    chords_source="fixtures/chords.json",
    output_path="user_downloads/chords_overlay.mp4",
    instrument="piano",            # "piano" or "guitar"
    position="bottom-center",
    bg_mode="black",               # "black", "green", or "studio"
    width=1080,
    height=1920,
    fps=30
)

# 2. Generate Vector SVG on demand
piano_svg = generate_piano_svg("G#m", width=680, height=330)
guitar_svg = generate_chord_svg("F#", width=340, height=420)
```
