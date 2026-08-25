"""
Video generator engine using imageio-ffmpeg for high quality MP4 video creation.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
from PIL import Image
import imageio
import imageio.v3 as iio
import numpy as np

try:
    from core.parser import load_chord_timeline, get_chord_segment_info
    from core.positioning import calculate_chord_box_coordinates, create_background
    from guitar.svg_renderer import generate_chord_svg
    from guitar.rasterizer import render_chord_image
    from piano.svg_renderer import generate_piano_svg
    from piano.rasterizer import render_piano_image
except ImportError:
    from ..core.parser import load_chord_timeline, get_chord_segment_info
    from ..core.positioning import calculate_chord_box_coordinates, create_background
    from ..guitar.svg_renderer import generate_chord_svg
    from ..guitar.rasterizer import render_chord_image
    from ..piano.svg_renderer import generate_piano_svg
    from ..piano.rasterizer import render_piano_image


def generate_chord_video(
    chords_source: Any,
    output_path: str = "chord_overlay.mp4",
    instrument: str = "guitar",
    position: str = "bottom-center",
    bg_mode: str = "black",
    show_card: Optional[bool] = None,
    input_video_path: Optional[str] = None,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    max_duration: Optional[float] = None,
    export_svg_dir: Optional[str] = None,
    show_progress: bool = True
) -> str:
    """
    Main generator that compiles chord timeline, renders SVG / Pillow diagrams,
    composites them onto background/video at requested position, and writes MP4 video.

    instrument:
      - 'guitar' (Default): 6-string guitar fretboard chart with nut markers and finger dots.
      - 'piano': 2-octave piano keyboard with glowing active key highlights and dynamic radiating light beams.

    bg_mode:
      - 'black' (Default): Pure black background (#000000) for 'Screen' / 'Add' blend mode overlay.
      - 'green': Pure green screen (#00FF00) for Chroma Key.
      - 'studio': Dark acoustic studio vignette.
    """
    instrument = instrument.lower().strip()
    if instrument not in ("guitar", "piano"):
        instrument = "guitar"

    if show_card is None:
        show_card = True if bg_mode == "studio" else False

    segments = load_chord_timeline(chords_source)
    if not segments:
        # Default demo progression if empty
        segments = [
            {"start": 0.0, "end": 2.5, "chord": "C"},
            {"start": 2.5, "end": 5.0, "chord": "G"},
            {"start": 5.0, "end": 7.5, "chord": "Am"},
            {"start": 7.5, "end": 10.0, "chord": "F"},
        ]

    # Calculate total duration
    total_duration = segments[-1]["end"]
    if max_duration and max_duration > 0:
        total_duration = min(total_duration, max_duration)

    # Determine dimensions based on input video if provided
    base_video_reader = None
    if input_video_path and os.path.exists(input_video_path):
        base_video_reader = iio.imiter(input_video_path)
        meta = iio.immeta(input_video_path)
        if "fps" in meta and meta["fps"]:
            fps = int(meta["fps"])
        if "size" in meta and meta["size"]:
            width, height = meta["size"]
        if show_progress:
            print(f"[+] Loaded base input video: {input_video_path} ({width}x{height} @ {fps}fps)")

    # Chord Box sizing (scaled nicely to instrument and video resolution)
    if instrument == "piano":
        box_w = max(520, int(680 * (width / 1080.0)))
        box_h = max(240, int(330 * (height / 1920.0)))
    else:
        box_scale = min(width / 1080.0, height / 1920.0) * 1.05
        box_w = max(260, int(350 * box_scale))
        box_h = max(320, int(430 * box_scale))

    # Optional: export pure SVGs for all unique chords
    if export_svg_dir:
        svg_out_dir = Path(export_svg_dir)
        svg_out_dir.mkdir(parents=True, exist_ok=True)
        unique_chords = set(s["chord"] for s in segments)
        for c in unique_chords:
            if instrument == "piano":
                svg_content = generate_piano_svg(c, width=box_w, height=box_h, show_card=show_card)
            else:
                svg_content = generate_chord_svg(c, show_card=show_card)
            safe_filename = f"{instrument}_" + c.replace("/", "_slash_").replace("#", "_sharp") + ".svg"
            with open(svg_out_dir / safe_filename, "w", encoding="utf-8") as f:
                f.write(svg_content)
        if show_progress:
            print(f"[+] Exported {len(unique_chords)} {instrument.upper()} SVG chord files to: {svg_out_dir}")

    box_x, box_y = calculate_chord_box_coordinates(
        position=position,
        canvas_w=width,
        canvas_h=height,
        box_w=box_w,
        box_h=box_h,
        margin_x=int(40 * (width / 1080.0)),
        margin_y=int(70 * (height / 1920.0))
    )

    if show_progress:
        print(f"\n=======================================================")
        print(f"[#] SVG {instrument.upper()} Chord Video Generator")
        print(f"=======================================================")
        print(f"  * Instrument:     {instrument.upper()}")
        print(f"  * Mode:           {bg_mode.upper()} Screen Overlay (Card: {'ON' if show_card else 'OFF/Transparent'})")
        print(f"  * Position:       {position} -> (X: {box_x}, Y: {box_y})")
        print(f"  * Video Size:     {width}x{height} ({width}:{height}) @ {fps} FPS")
        print(f"  * Total Duration: {total_duration:.2f} seconds ({int(total_duration * fps)} frames)")
        print(f"  * Output File:    {output_path}")
        print(f"=======================================================\n")

    # Pre-cache guitar diagrams (static fretboards); Piano renders dynamically with live streaming rays & pulse
    guitar_img_cache: Dict[str, Image.Image] = {}
    if instrument == "guitar":
        unique_chords = list(set(s["chord"] for s in segments))
        for c in unique_chords:
            guitar_img_cache[c] = render_chord_image(c, target_w=box_w, target_h=box_h, show_card=show_card)

    # Base background for standalone video
    canvas_bg = create_background(width, height, mode=bg_mode) if not base_video_reader else None

    # Setup Video Writer with imageio-ffmpeg
    output_path = os.path.abspath(output_path)
    total_frames = int(total_duration * fps)
    out_dir = Path(output_path).parent
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    writer = imageio.get_writer(
        output_path,
        fps=fps,
        codec="libx264",
        pixelformat="yuv420p",
        quality=8,
        macro_block_size=1
    )

    prev_prog = -1

    for frame_idx in range(total_frames):
        current_time = frame_idx / fps
        active_chord, chord_start_time = get_chord_segment_info(segments, current_time)
        chord_age = current_time - chord_start_time

        # 1. Base background frame
        if base_video_reader:
            try:
                raw_frame = next(base_video_reader)
                frame_img = Image.fromarray(raw_frame).convert("RGBA")
            except StopIteration:
                frame_img = canvas_bg.convert("RGBA")
        else:
            frame_img = canvas_bg.copy().convert("RGBA")

        # 2. Composite active chord diagram overlay
        if instrument == "piano":
            chord_diagram = render_piano_image(
                active_chord,
                target_w=box_w,
                target_h=box_h,
                show_card=show_card,
                current_time=current_time,
                chord_age=chord_age
            )
        else:
            chord_diagram = guitar_img_cache.get(active_chord)

        if chord_diagram:
            frame_img.paste(chord_diagram, (box_x, box_y), chord_diagram)

        # 3. Write frame to MP4
        rgb_frame = frame_img.convert("RGB")
        writer.append_data(np.array(rgb_frame))

        # Progress update
        if show_progress:
            prog = int((frame_idx + 1) / total_frames * 100)
            if prog != prev_prog and prog % 5 == 0:
                sys.stdout.write(f"\r[Rendering Video] {prog}% | Frame {frame_idx+1}/{total_frames} | Time: {current_time:.1f}s | Chord: {active_chord}   ")
                sys.stdout.flush()
                prev_prog = prog

    writer.close()
    if show_progress:
        print(f"\n\n[SUCCESS] Video successfully generated and saved to: {output_path}\n")

    return output_path
