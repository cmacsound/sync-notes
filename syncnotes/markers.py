"""Export parsed notes as markers in neutral and DAW-friendly formats.

The core outputs (JSON and CSV) are DAW-agnostic and always correct. DAW-specific
adapters live in :mod:`syncnotes.adapters`.
"""
from __future__ import annotations

import csv
import io
import json
from typing import List

from .notes import Note
from .timecode import DEFAULT_FRAME_RATE, format_timecode


def to_json(notes: List[Note], frame_rate: float = DEFAULT_FRAME_RATE) -> str:
    """Serialize notes to a JSON marker list."""
    payload = []
    for note in notes:
        entry = {
            "timecode": format_timecode(note.seconds, frame_rate, style="clock"),
            "seconds": round(note.seconds, 3),
            "text": note.text,
        }
        if note.end_seconds is not None:
            entry["end"] = format_timecode(note.end_seconds, frame_rate, style="clock")
        if note.source:
            entry["source"] = note.source
        if note.tags:
            entry["tags"] = note.tags
        payload.append(entry)
    return json.dumps(payload, indent=2)


def to_csv(notes: List[Note], frame_rate: float = DEFAULT_FRAME_RATE) -> str:
    """Serialize notes to CSV."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["timecode", "seconds", "text", "end", "source", "tags"])
    for note in notes:
        writer.writerow(
            [
                format_timecode(note.seconds, frame_rate, style="clock"),
                round(note.seconds, 3),
                note.text,
                format_timecode(note.end_seconds, frame_rate, style="clock")
                if note.end_seconds is not None
                else "",
                note.source or "",
                ";".join(note.tags),
            ]
        )
    return buffer.getvalue()


def to_reaper(notes: List[Note], frame_rate: float = DEFAULT_FRAME_RATE) -> str:
    """Generate a REAPER ReaScript (Lua) that inserts one marker per note."""
    from .adapters.reaper import reaper_script

    return reaper_script(notes, frame_rate)