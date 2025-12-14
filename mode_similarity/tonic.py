from __future__ import annotations

from dataclasses import dataclass


NOTE_TO_PC: dict[str, int] = {
    "C": 0,
    "B#": 0,
    "C#": 1,
    "DB": 1,
    "D": 2,
    "D#": 3,
    "EB": 3,
    "E": 4,
    "FB": 4,
    "E#": 5,
    "F": 5,
    "F#": 6,
    "GB": 6,
    "G": 7,
    "G#": 8,
    "AB": 8,
    "A": 9,
    "A#": 10,
    "BB": 10,
    "B": 11,
    "CB": 11,
}

PC_TO_SHARP_NAME: dict[int, str] = {
    0: "C",
    1: "C#",
    2: "D",
    3: "D#",
    4: "E",
    5: "F",
    6: "F#",
    7: "G",
    8: "G#",
    9: "A",
    10: "A#",
    11: "B",
}


def parse_tonic(value: str) -> int:
    s = value.strip()
    if not s:
        raise ValueError("empty tonic")
    # accept ints 0..11
    if s.isdigit():
        pc = int(s) % 12
        return pc
    # accept note names like C, Db, F#, Bb (case-insensitive, b/#)
    s = s.replace("♭", "b").replace("♯", "#")
    s = s.upper()
    if len(s) >= 2 and s[1] == "B":
        # already uppercase, 'b' -> 'B'
        pass
    pc = NOTE_TO_PC.get(s)
    if pc is None:
        raise ValueError(f"Unrecognized tonic {value!r}. Use 0..11 or a note name like C, F#, Bb.")
    return pc


def format_tonic(pc: int) -> str:
    return PC_TO_SHARP_NAME[int(pc) % 12]


