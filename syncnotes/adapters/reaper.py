"""REAPER adapter: generate a ReaScript (Lua) that inserts project markers.

REAPER exposes a Lua/Python scripting API. The generated script adds one project
marker per note. The marker function below (``AddProjectMarker``) is stable across
REAPER 6 and 7, but scripting APIs do evolve, so verify against your REAPER build
before relying on it in production.

This adapter only emits a script; it never bundles REAPER code or binaries.
"""
from __future__ import annotations

from typing import List

from ..notes import Note
from ..timecode import DEFAULT_FRAME_RATE, format_timecode


def reaper_script(notes: List[Note], frame_rate: float = DEFAULT_FRAME_RATE) -> str:
    """Return a Lua ReaScript that inserts one marker per note."""
    lines: List[str] = [
        "-- sync-notes generated ReaScript (Lua)",
        "-- Inserts one project marker per note at its timecode.",
        "-- Verify AddProjectMarker against your REAPER version if markers do not appear.",
        "",
        "local notes = {",
    ]
    for note in notes:
        name = note.text.replace('"', '\\"').replace("\n", " ")
        timecode = format_timecode(note.seconds, frame_rate, style="clock")
        lines.append(f'  {{ pos = {note.seconds:.3f}, name = "{name}", tc = "{timecode}" }},')
    lines.append("}")
    lines.append("")
    lines.append("local proj = 0  -- 0 refers to the active project")
    lines.append("for i, note in ipairs(notes) do")
    lines.append("  reaper.AddProjectMarker(proj, false, note.pos, -1, note.name, 0)")
    lines.append("end")
    lines.append(
        'reaper.ShowConsoleMsg(string.format("sync-notes: inserted %d markers\\n", #notes))'
    )
    lines.append("")
    return "\n".join(lines)