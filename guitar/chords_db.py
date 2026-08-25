"""
Guitar chord database and algorithmic CAGED / Barre transposition fallback engine.
"""

import re
from typing import Any, Dict, Optional

# Frets array: [E6, A5, D4, G3, B2, E1]
# -1 = Mute (X), 0 = Open (O), >0 = Fret number
# barre: {"fret": int, "from": int (1-6), "to": int (1-6)} where 1=High E, 6=Low E

GUITAR_CHORD_DB: Dict[str, Dict[str, Any]] = {
    # --- C Chords ---
    "C": {"frets": [-1, 3, 2, 0, 1, 0]},
    "Cm": {"frets": [-1, 3, 5, 5, 4, 3], "barre": {"fret": 3, "from": 1, "to": 5}},
    "C7": {"frets": [-1, 3, 2, 3, 1, 0]},
    "Cm7": {"frets": [-1, 3, 5, 3, 4, 3], "barre": {"fret": 3, "from": 1, "to": 5}},
    "Cmaj7": {"frets": [-1, 3, 2, 0, 0, 0]},
    "Cdim": {"frets": [-1, -1, 1, 2, 1, 2]},
    "Cdim7": {"frets": [-1, 3, 4, 2, 4, 2]},
    "Caug": {"frets": [-1, 3, 2, 1, 1, 0]},
    "Csus2": {"frets": [-1, 3, 0, 0, 1, 0]},
    "Csus4": {"frets": [-1, 3, 3, 0, 1, 1]},
    "Cadd9": {"frets": [-1, 3, 2, 0, 3, 0]},
    "C6": {"frets": [-1, 3, 2, 2, 1, 0]},
    "C9": {"frets": [-1, 3, 2, 3, 3, 3], "barre": {"fret": 3, "from": 1, "to": 3}},
    "C5": {"frets": [-1, 3, 5, 5, -1, -1]},

    # --- C# / Db Chords ---
    "C#": {"frets": [-1, 4, 6, 6, 6, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "Db": {"frets": [-1, 4, 6, 6, 6, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "C#m": {"frets": [-1, 4, 6, 6, 5, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "Dbm": {"frets": [-1, 4, 6, 6, 5, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "C#7": {"frets": [-1, 4, 6, 4, 6, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "Db7": {"frets": [-1, 4, 6, 4, 6, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "C#m7": {"frets": [-1, 4, 6, 4, 5, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "Dbm7": {"frets": [-1, 4, 6, 4, 5, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "C#maj7": {"frets": [-1, 4, 6, 5, 6, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "Dbmaj7": {"frets": [-1, 4, 6, 5, 6, 4], "barre": {"fret": 4, "from": 1, "to": 5}},
    "C#dim": {"frets": [-1, -1, 2, 3, 2, 3]},
    "C#dim7": {"frets": [-1, 4, 5, 3, 5, 3]},
    "C#aug": {"frets": [-1, 4, 3, 2, 2, -1]},
    "C#sus4": {"frets": [-1, 4, 6, 6, 7, 4], "barre": {"fret": 4, "from": 1, "to": 5}},

    # --- D Chords ---
    "D": {"frets": [-1, -1, 0, 2, 3, 2]},
    "Dm": {"frets": [-1, -1, 0, 2, 3, 1]},
    "D7": {"frets": [-1, -1, 0, 2, 1, 2]},
    "Dm7": {"frets": [-1, -1, 0, 2, 1, 1]},
    "Dmaj7": {"frets": [-1, -1, 0, 2, 2, 2]},
    "Ddim": {"frets": [-1, -1, 0, 1, 3, 1]},
    "Ddim7": {"frets": [-1, -1, 0, 1, 0, 1]},
    "Daug": {"frets": [-1, -1, 0, 3, 3, 2]},
    "Dsus2": {"frets": [-1, -1, 0, 2, 3, 0]},
    "Dsus4": {"frets": [-1, -1, 0, 2, 3, 3]},
    "Dadd9": {"frets": [-1, -1, 0, 2, 5, 2]},
    "D6": {"frets": [-1, -1, 0, 2, 0, 2]},
    "D9": {"frets": [-1, 5, 4, 5, 5, 5], "barre": {"fret": 5, "from": 1, "to": 3}},
    "D5": {"frets": [-1, -1, 0, 2, 3, -1]},

    # --- D# / Eb Chords ---
    "D#": {"frets": [-1, 6, 8, 8, 8, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "Eb": {"frets": [-1, 6, 8, 8, 8, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "D#m": {"frets": [-1, 6, 8, 8, 7, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "Ebm": {"frets": [-1, 6, 8, 8, 7, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "D#7": {"frets": [-1, 6, 8, 6, 8, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "Eb7": {"frets": [-1, 6, 8, 6, 8, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "D#m7": {"frets": [-1, 6, 8, 6, 7, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "Ebm7": {"frets": [-1, 6, 8, 6, 7, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "D#maj7": {"frets": [-1, 6, 8, 7, 8, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "Ebmaj7": {"frets": [-1, 6, 8, 7, 8, 6], "barre": {"fret": 6, "from": 1, "to": 5}},
    "Ebdim": {"frets": [-1, -1, 1, 2, 4, 2]},
    "Ebsus4": {"frets": [-1, 6, 8, 8, 9, 6], "barre": {"fret": 6, "from": 1, "to": 5}},

    # --- E Chords ---
    "E": {"frets": [0, 2, 2, 1, 0, 0]},
    "Em": {"frets": [0, 2, 2, 0, 0, 0]},
    "E7": {"frets": [0, 2, 0, 1, 0, 0]},
    "Em7": {"frets": [0, 2, 0, 0, 0, 0]},
    "Emaj7": {"frets": [0, 2, 1, 1, 0, 0]},
    "Edim": {"frets": [-1, -1, 2, 3, 2, 3]},
    "Edim7": {"frets": [0, 1, 2, 0, 2, 0]},
    "Eaug": {"frets": [0, 3, 2, 1, 1, 0]},
    "Esus2": {"frets": [0, 2, 4, 4, 0, 0]},
    "Esus4": {"frets": [0, 2, 2, 2, 0, 0]},
    "Eadd9": {"frets": [0, 2, 2, 1, 0, 2]},
    "E6": {"frets": [0, 2, 2, 1, 2, 0]},
    "E9": {"frets": [0, 2, 0, 1, 0, 2]},
    "E5": {"frets": [0, 2, 2, -1, -1, -1]},

    # --- F Chords ---
    "F": {"frets": [1, 3, 3, 2, 1, 1], "barre": {"fret": 1, "from": 1, "to": 6}},
    "Fm": {"frets": [1, 3, 3, 1, 1, 1], "barre": {"fret": 1, "from": 1, "to": 6}},
    "F7": {"frets": [1, 3, 1, 2, 1, 1], "barre": {"fret": 1, "from": 1, "to": 6}},
    "Fm7": {"frets": [1, 3, 1, 1, 1, 1], "barre": {"fret": 1, "from": 1, "to": 6}},
    "Fmaj7": {"frets": [-1, -1, 3, 2, 1, 0]},
    "Fdim": {"frets": [-1, -1, 3, 4, 3, 4]},
    "Fdim7": {"frets": [1, 2, 0, 1, 0, 1]},
    "Faug": {"frets": [-1, -1, 3, 2, 2, 1]},
    "Fsus2": {"frets": [-1, -1, 3, 0, 1, 1]},
    "Fsus4": {"frets": [1, 3, 3, 3, 1, 1], "barre": {"fret": 1, "from": 1, "to": 6}},
    "Fadd9": {"frets": [-1, -1, 3, 2, 1, 3]},
    "F6": {"frets": [-1, -1, 3, 2, 3, 1]},
    "F5": {"frets": [1, 3, 3, -1, -1, -1]},

    # --- F# / Gb Chords ---
    "F#": {"frets": [2, 4, 4, 3, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "Gb": {"frets": [2, 4, 4, 3, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "F#m": {"frets": [2, 4, 4, 2, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "Gbm": {"frets": [2, 4, 4, 2, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "F#7": {"frets": [2, 4, 2, 3, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "Gb7": {"frets": [2, 4, 2, 3, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "F#m7": {"frets": [2, 4, 2, 2, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "Gbm7": {"frets": [2, 4, 2, 2, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "F#maj7": {"frets": [2, 4, 3, 3, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "Gbmaj7": {"frets": [2, 4, 3, 3, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "F#dim": {"frets": [-1, -1, 4, 5, 4, 5]},
    "F#dim7": {"frets": [2, 3, 1, 2, 1, 2]},
    "F#aug": {"frets": [2, 1, 0, 3, 3, 2]},
    "F#sus4": {"frets": [2, 4, 4, 4, 2, 2], "barre": {"fret": 2, "from": 1, "to": 6}},
    "F#5": {"frets": [2, 4, 4, -1, -1, -1]},

    # --- G Chords ---
    "G": {"frets": [3, 2, 0, 0, 0, 3]},
    "Gm": {"frets": [3, 5, 5, 3, 3, 3], "barre": {"fret": 3, "from": 1, "to": 6}},
    "G7": {"frets": [3, 2, 0, 0, 0, 1]},
    "Gm7": {"frets": [3, 5, 3, 3, 3, 3], "barre": {"fret": 3, "from": 1, "to": 6}},
    "Gmaj7": {"frets": [3, 2, 0, 0, 0, 2]},
    "Gdim": {"frets": [-1, -1, 5, 6, 5, 6]},
    "Gdim7": {"frets": [-1, -1, 2, 3, 2, 3]},
    "Gaug": {"frets": [3, 2, 1, 0, 0, 3]},
    "Gsus2": {"frets": [3, 0, 0, 0, 3, 3]},
    "Gsus4": {"frets": [3, 3, 0, 0, 1, 3]},
    "Gadd9": {"frets": [3, 2, 0, 2, 0, 3]},
    "G6": {"frets": [3, 2, 0, 0, 0, 0]},
    "G9": {"frets": [3, 0, 0, 2, 0, 1]},
    "G5": {"frets": [3, 5, 5, -1, -1, -1]},

    # --- G# / Ab Chords ---
    "G#": {"frets": [4, 6, 6, 5, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "Ab": {"frets": [4, 6, 6, 5, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "G#m": {"frets": [4, 6, 6, 4, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "Abm": {"frets": [4, 6, 6, 4, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "G#7": {"frets": [4, 6, 4, 5, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "Ab7": {"frets": [4, 6, 4, 5, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "G#m7": {"frets": [4, 6, 4, 4, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "Abm7": {"frets": [4, 6, 4, 4, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "G#maj7": {"frets": [4, 6, 5, 5, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "Abmaj7": {"frets": [4, 6, 5, 5, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "G#dim": {"frets": [-1, -1, 6, 7, 6, 7]},
    "G#dim7": {"frets": [-1, -1, 3, 4, 3, 4]},
    "G#aug": {"frets": [-1, -1, 6, 5, 5, 4]},
    "G#sus4": {"frets": [4, 6, 6, 6, 4, 4], "barre": {"fret": 4, "from": 1, "to": 6}},
    "G#5": {"frets": [4, 6, 6, -1, -1, -1]},

    # --- A Chords ---
    "A": {"frets": [-1, 0, 2, 2, 2, 0]},
    "Am": {"frets": [-1, 0, 2, 2, 1, 0]},
    "A7": {"frets": [-1, 0, 2, 0, 2, 0]},
    "Am7": {"frets": [-1, 0, 2, 0, 1, 0]},
    "Amaj7": {"frets": [-1, 0, 2, 1, 2, 0]},
    "Adim": {"frets": [-1, 0, 1, 2, 1, -1]},
    "Adim7": {"frets": [-1, 0, 2, 0, 2, 0]},
    "Aaug": {"frets": [-1, 0, 3, 2, 2, 1]},
    "Asus2": {"frets": [-1, 0, 2, 2, 0, 0]},
    "Asus4": {"frets": [-1, 0, 2, 2, 3, 0]},
    "Aadd9": {"frets": [-1, 0, 2, 4, 2, 0]},
    "A6": {"frets": [-1, 0, 2, 2, 2, 2]},
    "A9": {"frets": [-1, 0, 2, 4, 2, 3]},
    "A5": {"frets": [-1, 0, 2, 2, -1, -1]},

    # --- A# / Bb Chords ---
    "A#": {"frets": [-1, 1, 3, 3, 3, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "Bb": {"frets": [-1, 1, 3, 3, 3, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "A#m": {"frets": [-1, 1, 3, 3, 2, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "Bbm": {"frets": [-1, 1, 3, 3, 2, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "A#7": {"frets": [-1, 1, 3, 1, 3, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "Bb7": {"frets": [-1, 1, 3, 1, 3, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "A#m7": {"frets": [-1, 1, 3, 1, 2, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "Bbm7": {"frets": [-1, 1, 3, 1, 2, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "A#maj7": {"frets": [-1, 1, 3, 2, 3, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "Bbmaj7": {"frets": [-1, 1, 3, 2, 3, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "Bbdim": {"frets": [-1, 1, 2, 3, 2, -1]},
    "Bbsus4": {"frets": [-1, 1, 3, 3, 4, 1], "barre": {"fret": 1, "from": 1, "to": 5}},
    "Bb5": {"frets": [-1, 1, 3, 3, -1, -1]},

    # --- B Chords ---
    "B": {"frets": [-1, 2, 4, 4, 4, 2], "barre": {"fret": 2, "from": 1, "to": 5}},
    "Bm": {"frets": [-1, 2, 4, 4, 3, 2], "barre": {"fret": 2, "from": 1, "to": 5}},
    "B7": {"frets": [-1, 2, 1, 2, 0, 2]},
    "Bm7": {"frets": [-1, 2, 4, 2, 3, 2], "barre": {"fret": 2, "from": 1, "to": 5}},
    "Bmaj7": {"frets": [-1, 2, 4, 3, 4, 2], "barre": {"fret": 2, "from": 1, "to": 5}},
    "Bdim": {"frets": [-1, 2, 3, 4, 3, -1]},
    "Bdim7": {"frets": [-1, 2, 0, 1, 0, 1]},
    "Baug": {"frets": [-1, 2, 1, 0, 0, 3]},
    "Bsus2": {"frets": [-1, 2, 4, 4, 2, 2], "barre": {"fret": 2, "from": 1, "to": 5}},
    "Bsus4": {"frets": [-1, 2, 4, 4, 5, 2], "barre": {"fret": 2, "from": 1, "to": 5}},
    "Badd9": {"frets": [-1, 2, 4, 4, 2, 2], "barre": {"fret": 2, "from": 1, "to": 5}},
    "B5": {"frets": [-1, 2, 4, 4, -1, -1]},

    # --- Slash / Inversion Chords ---
    "D/F#": {"frets": [2, 0, 0, 2, 3, 2]},
    "C/E": {"frets": [0, 3, 2, 0, 1, 0]},
    "C/G": {"frets": [3, 3, 2, 0, 1, 0]},
    "G/B": {"frets": [-1, 2, 0, 0, 0, 3]},
    "F/A": {"frets": [-1, 0, 3, 2, 1, 1]},
    "Am/G": {"frets": [3, 0, 2, 2, 1, 0]},
    "A/C#": {"frets": [-1, 4, 2, 2, 2, 0]},
}

SEMITONE_MAP = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4,
    "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10,
    "B": 11
}


def resolve_guitar_chord(chord_name: str) -> Dict[str, Any]:
    """
    Looks up chord in database. If missing, dynamically computes CAGED / Barre
    chord voicing via E-shape (Root 6) or A-shape (Root 5) transposition.
    """
    clean_name = chord_name.strip()
    if not clean_name or clean_name.upper() in ("N.C.", "NONE", "SILENCE", "REST"):
        return {"name": clean_name or "N.C.", "frets": [-1, -1, -1, -1, -1, -1]}

    # Direct match in dictionary
    if clean_name in GUITAR_CHORD_DB:
        res = dict(GUITAR_CHORD_DB[clean_name])
        res["name"] = clean_name
        return res

    # Algorithmic transposition fallback
    match = re.match(r"^([A-G][#b]?)(.*)$", clean_name)
    if not match:
        return {"name": clean_name, "frets": [0, 2, 2, 1, 0, 0]}

    root = match.group(1)
    quality = match.group(2).lower().strip()
    root_val = SEMITONE_MAP.get(root, 0)

    # Choose Barre Shape (E-shape Root 6 vs A-shape Root 5)
    if root_val >= 5:
        # Root 6 (E-shape barre at fret = root_val - 4)
        fret = root_val - 4
        if quality in ("m", "min", "-"):
            frets = [fret, fret + 2, fret + 2, fret, fret, fret]
        elif quality in ("7", "dom7"):
            frets = [fret, fret + 2, fret, fret + 1, fret, fret]
        elif quality in ("m7", "min7"):
            frets = [fret, fret + 2, fret, fret, fret, fret]
        elif quality in ("maj7", "m7+"):
            frets = [fret, fret + 2, fret + 1, fret + 1, fret, fret]
        else:
            frets = [fret, fret + 2, fret + 2, fret + 1, fret, fret]
        barre = {"fret": fret, "from": 1, "to": 6}
    else:
        # Root 5 (A-shape barre at fret = (root_val - 9) % 12)
        fret = (root_val - 9) % 12
        if quality in ("m", "min", "-"):
            frets = [-1, fret, fret + 2, fret + 2, fret + 1, fret]
        elif quality in ("7", "dom7"):
            frets = [-1, fret, fret + 2, fret, fret + 2, fret]
        elif quality in ("m7", "min7"):
            frets = [-1, fret, fret + 2, fret, fret + 1, fret]
        elif quality in ("maj7", "m7+"):
            frets = [-1, fret, fret + 2, fret + 1, fret + 2, fret]
        else:
            frets = [-1, fret, fret + 2, fret + 2, fret + 2, fret]
        barre = {"fret": fret, "from": 1, "to": 5}

    return {"name": clean_name, "frets": frets, "barre": barre}
