"""Optional alignment of notes to a transcription.

When a transcript is available, note anchors can be snapped to the nearest spoken
word so markers land on what was actually said instead of an approximate timecode.
Without a transcript, notes pass through unchanged.
"""
from __future__ import annotations

from typing import Dict, List

from .notes import Note


def align_to_transcript(notes: List[Note], transcript: List[Dict]) -> List[Note]:
    """Snap each note to the nearest transcript word start.

    ``transcript`` is a list of dicts with a ``start`` key in seconds (as produced
    by :func:`syncnotes.transcribe.transcribe`). An empty or missing transcript
    returns the notes unchanged.
    """
    if not transcript:
        return notes

    starts = [w["start"] for w in transcript if w.get("start") is not None]
    if not starts:
        return notes

    aligned: List[Note] = []
    for note in notes:
        nearest = min(starts, key=lambda start: abs(start - note.seconds))
        aligned.append(
            Note(
                seconds=nearest,
                text=note.text,
                timecode=note.timecode,
                end_seconds=note.end_seconds,
                source=note.source,
                tags=note.tags,
            )
        )
    return aligned