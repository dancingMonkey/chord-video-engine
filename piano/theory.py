"""
Piano chord pitch class resolver and note breakdown generator for all chords and slash inversions.
"""

import re
from typing import Any, Dict, List, Set

PITCH_NAMES_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
PITCH_NAMES_FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

ROOT_PITCH_MAP = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4,
    "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10,
    "B": 11,
}


def get_piano_chord_data(chord_name: str) -> Dict[str, Any]:
    """
    Analyzes any chord name and computes active chromatic pitch classes (0-11),
    note names, and optional slash bass note for piano keyboard rendering.
    """
    clean = chord_name.strip()
    if not clean or clean.upper() in ("N.C.", "NONE", "SILENCE", "REST"):
        return {
            "name": clean or "N.C.",
            "pitches": set(),
            "bass_pitch": None,
            "note_names": [],
            "notes_str": ""
        }

    base_chord_str = clean
    bass_note = None
    bass_pitch = None
    if "/" in clean:
        parts = clean.split("/", 1)
        base_chord_str = parts[0].strip()
        bass_note = parts[1].strip()
        bass_pitch = ROOT_PITCH_MAP.get(bass_note)

    match = re.match(r"^([A-G][#b]?)(.*)$", base_chord_str)
    if not match:
        root_pitch = 0
        root_name = "C"
        quality = ""
    else:
        root_name = match.group(1)
        quality = match.group(2).lower().strip()
        root_pitch = ROOT_PITCH_MAP.get(root_name, 0)

    use_flats = "b" in root_name or quality in ("m", "dim", "min")
    intervals = [0, 4, 7]  # Default Major triad

    if quality in ("m", "min", "-") or (quality.startswith("m") and not quality.startswith("maj")):
        if "7" in quality:
            intervals = [0, 3, 7, 10]
        elif "9" in quality:
            intervals = [0, 3, 7, 10, 2]
        elif "6" in quality:
            intervals = [0, 3, 7, 9]
        elif "maj7" in quality or "m(maj7)" in quality:
            intervals = [0, 3, 7, 11]
        else:
            intervals = [0, 3, 7]
    elif quality in ("7", "dom7"):
        intervals = [0, 4, 7, 10]
    elif quality in ("maj7", "m7+", "major7"):
        intervals = [0, 4, 7, 11]
    elif quality in ("dim", "dim7", "°"):
        intervals = [0, 3, 6, 9]
    elif quality in ("m7b5", "ø", "half-dim"):
        intervals = [0, 3, 6, 10]
    elif quality in ("aug", "+", "aug7"):
        intervals = [0, 4, 8] if "7" not in quality else [0, 4, 8, 10]
    elif quality in ("sus4", "sus"):
        intervals = [0, 5, 7] if "7" not in quality else [0, 5, 7, 10]
    elif quality in ("sus2",):
        intervals = [0, 2, 7]
    elif quality in ("add9", "add2"):
        intervals = [0, 4, 7, 2]
    elif quality in ("9", "dom9"):
        intervals = [0, 4, 7, 10, 2]
    elif quality in ("maj9",):
        intervals = [0, 4, 7, 11, 2]
    elif quality in ("6", "maj6"):
        intervals = [0, 4, 7, 9]
    elif quality in ("5",):
        intervals = [0, 7]

    pitches = set((root_pitch + i) % 12 for i in intervals)
    if bass_pitch is not None:
        pitches.add(bass_pitch)

    name_table = PITCH_NAMES_FLAT if use_flats else PITCH_NAMES_SHARP
    note_names = [name_table[(root_pitch + i) % 12] for i in intervals]
    if bass_note and bass_note not in note_names:
        note_names = [bass_note] + note_names
    notes_str = " • ".join(note_names)

    return {
        "name": clean,
        "pitches": pitches,
        "bass_pitch": bass_pitch,
        "note_names": note_names,
        "notes_str": notes_str,
        "name_table": name_table
    }
