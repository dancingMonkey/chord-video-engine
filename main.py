"""
Main entry point for Chord Video Generator (CLI & Interactive mode).
"""

import argparse
import sys
from pathlib import Path

# Add chord-video-engine root to sys.path
pkg_dir = Path(__file__).parent.resolve()
if str(pkg_dir) not in sys.path:
    sys.path.insert(0, str(pkg_dir))
if str(pkg_dir.parent) not in sys.path:
    sys.path.insert(0, str(pkg_dir.parent))

try:
    from core.positioning import POSITION_OPTIONS
    from video.generator import generate_chord_video
    from guitar.svg_renderer import generate_chord_svg
    from piano.svg_renderer import generate_piano_svg
except ImportError:
    from chord_video_engine.core.positioning import POSITION_OPTIONS
    from chord_video_engine.video.generator import generate_chord_video
    from chord_video_engine.guitar.svg_renderer import generate_chord_svg
    from chord_video_engine.piano.svg_renderer import generate_piano_svg


def interactive_prompt_flow():
    """Interactive user prompt when script is run without CLI arguments."""
    print("=" * 65)
    print("[#]  SVG INSTRUMENT CHORD VIDEO GENERATOR  [#]")
    print("=" * 65)

    print("Choose Instrument:")
    print("  [1] Guitar (Chord Fretboard Diagram) [Default]")
    print("  [2] Piano (Glowing 2-Octave Keyboard Diagram)")
    inst_choice = input("\nEnter instrument [1-2] (Press Enter for 'Guitar'): ").strip()
    instrument = "piano" if inst_choice == "2" else "guitar"

    print("\nChoose chord box position on video:")
    for idx, pos in enumerate(POSITION_OPTIONS, start=1):
        suffix = " [Default]" if pos == "bottom-center" else ""
        print(f"  [{idx}] {pos}{suffix}")

    pos_choice = input(f"\nEnter position [1-{len(POSITION_OPTIONS)}] (Press Enter for 'bottom-center'): ").strip()
    if pos_choice.isdigit() and 1 <= int(pos_choice) <= len(POSITION_OPTIONS):
        position = POSITION_OPTIONS[int(pos_choice) - 1]
    else:
        position = "bottom-center"

    print(f"\nSelected Position: {position}")

    print("\nSelect Output Mode / Background:")
    print("  [1] Pure Black (#000000) - For 1-click 'Screen' / 'Add' overlay in CapCut/Premiere/InShot [Default]")
    print("  [2] Green Screen (#00FF00) - For standard Chroma Keying")
    print("  [3] Studio Card - Dark acoustic studio backdrop")
    print("  [4] Overlay onto existing background video file")

    bg_choice = input("\nEnter choice [1-4] (Press Enter for [1]): ").strip()
    bg_mode = "black"
    input_video_path = None

    if bg_choice == "2":
        bg_mode = "green"
    elif bg_choice == "3":
        bg_mode = "studio"
    elif bg_choice == "4":
        input_video_path = input("Enter path to background MP4 video: ").strip()

    # Chords source
    default_chords_file = "midiocrelabs-engine/fixtures/free/chords.json"
    print(f"\nEnter chords source:")
    print(f"  * JSON file path (Default: '{default_chords_file}')")
    print(f"  * Or comma-separated chords (e.g. 'C, G, Am, F')")
    c_source = input(f"Chords source (Press Enter for default fixture): ").strip()
    if not c_source:
        c_source = default_chords_file

    out_name = f"{instrument}_chord_overlay.mp4"
    custom_out = input(f"\nOutput MP4 filename (Press Enter for '{out_name}'): ").strip()
    if custom_out:
        out_name = custom_out

    return {
        "instrument": instrument,
        "chords_source": c_source,
        "position": position,
        "bg_mode": bg_mode,
        "input_video_path": input_video_path,
        "output_path": out_name,
        "fps": 30,
        "width": 1080,
        "height": 1920
    }


def main():
    parser = argparse.ArgumentParser(
        description="SVG Instrument Chord Video Generator (Guitar Fretboards & Glowing Radiant Piano Keyboards)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 1. Generate Glowing Radiant Piano Video on Black Background (Screen blend mode ready):
  python -m chord_engine --instrument piano --chords-file midiocrelabs-engine/fixtures/free/chords.json --position bottom-center --output piano_overlay.mp4

  # 2. Generate Guitar Fretboard Video on Green Screen:
  python -m chord_engine --instrument guitar --chords-file "C, G, Am, F" --mode green --position center-left --output guitar_chords.mp4

  # 3. Export pure vector SVG files for all chords in song:
  python -m chord_engine --instrument piano --chords-file midiocrelabs-engine/fixtures/free/chords.json --export-svg-dir exported_svgs/

  # 4. Interactive Mode (No arguments):
  python -m chord_engine
        """
    )
    parser.add_argument(
        "--instrument",
        choices=["guitar", "piano"],
        default=None,
        help="Instrument diagram: 'guitar' (6-string fretboard) or 'piano' (glowing 2-octave keyboard)"
    )
    parser.add_argument(
        "--chords-file", "-c",
        type=str,
        default=None,
        help="Path to chords.json / song.json or comma-separated chord list string (e.g. 'C, G, Am, F')"
    )
    parser.add_argument(
        "--position", "-p",
        choices=POSITION_OPTIONS,
        default="bottom-center",
        help="Position of chord box on canvas (Default: bottom-center)"
    )
    parser.add_argument(
        "--mode", "-m",
        choices=["black", "green", "studio"],
        default="black",
        help="Background mode: 'black' (Screen blend mode), 'green' (Chroma Key), or 'studio'"
    )
    parser.add_argument(
        "--card",
        action="store_true",
        default=None,
        help="Force show/hide translucent backing card behind chord diagram"
    )
    parser.add_argument(
        "--input-video", "-i",
        type=str,
        default=None,
        help="Optional base video file path to overlay chords onto"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="chord_overlay.mp4",
        help="Output video MP4 file path (Default: chord_overlay.mp4)"
    )
    parser.add_argument(
        "--duration", "-d",
        type=float,
        default=None,
        help="Maximum duration in seconds (optional)"
    )
    parser.add_argument(
        "--width",
        type=int,
        default=1080,
        help="Video canvas width (Default: 1080)"
    )
    parser.add_argument(
        "--height",
        type=int,
        default=1920,
        help="Video canvas height (Default: 1920)"
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="Video frame rate (Default: 30)"
    )
    parser.add_argument(
        "--export-svg-dir",
        type=str,
        default=None,
        help="Optional directory path to export pure vector SVG chord files"
    )

    args = parser.parse_args()

    # If no chords source or instrument specified and stdin is interactive terminal, trigger interactive flow
    if args.chords_file is None and args.instrument is None and sys.stdin.isatty():
        cfg = interactive_prompt_flow()
        generate_chord_video(
            chords_source=cfg["chords_source"],
            output_path=cfg["output_path"],
            instrument=cfg["instrument"],
            position=cfg["position"],
            bg_mode=cfg["bg_mode"],
            input_video_path=cfg["input_video_path"],
            width=cfg["width"],
            height=cfg["height"],
            fps=cfg["fps"],
            show_progress=True
        )
    else:
        # Fallback to default fixture if not provided
        chords_src = args.chords_file or "midiocrelabs-engine/fixtures/free/chords.json"
        inst = args.instrument or "guitar"

        generate_chord_video(
            chords_source=chords_src,
            output_path=args.output,
            instrument=inst,
            position=args.position,
            bg_mode=args.mode,
            show_card=args.card,
            input_video_path=args.input_video,
            width=args.width,
            height=args.height,
            fps=args.fps,
            max_duration=args.duration,
            export_svg_dir=args.export_svg_dir,
            show_progress=True
        )


if __name__ == "__main__":
    main()
