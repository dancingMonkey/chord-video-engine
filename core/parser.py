"""
Timeline and chord progression parsing for chords.json, song.json, and string notation.
"""

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def load_chord_timeline(chords_input: Any) -> List[Dict[str, Any]]:
    """
    Parses chord data from:
    1. JSON file path (e.g. fixtures/free/chords.json)
    2. JSON string
    3. Comma / hyphen-separated chord string list (e.g. "C, G, Am, F" or "F#:0-2, G#m:2-5")
    """
    segments: List[Dict[str, Any]] = []

    if isinstance(chords_input, str):
        path = Path(chords_input)
        if path.exists() and path.is_file():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "segments" in data:
                    return data["segments"]
                elif isinstance(data, list):
                    return data
        else:
            # Check if JSON string
            try:
                data = json.loads(chords_input)
                if isinstance(data, dict) and "segments" in data:
                    return data["segments"]
                elif isinstance(data, list):
                    return data
            except Exception:
                pass

            # Parse string notation like "C G Am F" or "C:0-2, G:2-4"
            parts = [p.strip() for p in re.split(r"[,|\-\s]+", chords_input) if p.strip()]
            curr_time = 0.0
            default_dur = 2.0
            for p in parts:
                if ":" in p:
                    cname, timing = p.split(":", 1)
                    if "-" in timing:
                        st, et = timing.split("-", 1)
                        segments.append({"chord": cname.strip(), "start": float(st), "end": float(et)})
                        curr_time = float(et)
                    else:
                        dur = float(timing)
                        segments.append({"chord": cname.strip(), "start": curr_time, "end": curr_time + dur})
                        curr_time += dur
                else:
                    segments.append({"chord": p.strip(), "start": curr_time, "end": curr_time + default_dur})
                    curr_time += default_dur

    return segments


def get_chord_at_time(segments: List[Dict[str, Any]], t: float) -> Optional[str]:
    """Finds the active chord at time t (in seconds)."""
    chord, _ = get_chord_segment_info(segments, t)
    return chord


def get_chord_segment_info(segments: List[Dict[str, Any]], t: float) -> Tuple[str, float]:
    """Finds the active chord and its start timestamp at time t (in seconds)."""
    for seg in segments:
        if seg["start"] <= t < seg["end"]:
            return seg["chord"], seg["start"]
    # Fallback to closest or last segment if within range
    if segments and t >= segments[-1]["start"]:
        return segments[-1]["chord"], segments[-1]["start"]
    if segments and t < segments[0]["start"]:
        return segments[0]["chord"], segments[0]["start"]
    return "C", 0.0
