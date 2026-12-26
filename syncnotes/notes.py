"""Load and normalize review notes from JSON, CSV, or Markdown.

Notes live in many places (Frame.io, Slack, email, Word, Google Docs) in many
shapes. These parsers fold them into one normalized ``Note`` list so the rest of
the tool only deals with a single structure.
"""
from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from .timecode import DEFAULT_FRAME_RATE, parse_timecode


@dataclass
class Note:
    """A single review note anchored to a timecode."""

    seconds: float
    text: str
    timecode: str = ""
    end_seconds: Optional[float] = None
    source: Optional[str] = None
    tags: List[str] = field(default_factory=list)


def load_notes(path, frame_rate: float = DEFAULT_FRAME_RATE) -> List[Note]:
    """Load notes from a file, dispatching on extension."""
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".json":
        return parse_json_notes(p, frame_rate)
    if suffix == ".csv":
        return parse_csv_notes(p, frame_rate)
    if suffix in (".md", ".markdown", ".txt"):
        return parse_markdown_notes(p, frame_rate)
    raise ValueError(
        f"unsupported notes format: {suffix!r} (use .json, .csv, .md, or .txt)"
    )


def parse_json_notes(path, frame_rate: float = DEFAULT_FRAME_RATE) -> List[Note]:
    """Parse a JSON notes file.

    Accepts either a top-level list or an object with a ``notes`` key. Each item
    may use ``timecode``/``time``/``tc``/``start`` for the anchor and
    ``text``/``note``/``comment`` for the body.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("notes", [])

    notes: List[Note] = []
    for item in data:
        anchor = _first(item, "timecode", "time", "tc", "start")
        if anchor is None:
            continue
        body = _first(item, "text", "note", "comment") or ""
        end = _first(item, "end", "end_timecode", "end_time")
        notes.append(
            Note(
                seconds=parse_timecode(anchor, frame_rate),
                text=str(body).strip(),
                timecode=str(anchor),
                end_seconds=parse_timecode(end, frame_rate) if end else None,
                source=item.get("source"),
                tags=item.get("tags") or [],
            )
        )
    notes.sort(key=lambda n: n.seconds)
    return notes


def parse_csv_notes(path, frame_rate: float = DEFAULT_FRAME_RATE) -> List[Note]:
    """Parse a CSV notes file with a header row."""
    notes: List[Note] = []
    with Path(path).open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            clean = {(k or "").strip().lower(): (v or "") for k, v in row.items()}
            anchor = clean.get("timecode") or clean.get("time") or clean.get("tc") or clean.get("start")
            if not anchor:
                continue
            body = clean.get("text") or clean.get("note") or clean.get("comment") or ""
            end = clean.get("end") or clean.get("end_timecode")
            tags = [t.strip() for t in re.split(r"[;,|]", clean.get("tags", "")) if t.strip()]
            notes.append(
                Note(
                    seconds=parse_timecode(anchor, frame_rate),
                    text=body.strip(),
                    timecode=anchor,
                    end_seconds=parse_timecode(end, frame_rate) if end else None,
                    source=clean.get("source") or None,
                    tags=tags,
                )
            )
    notes.sort(key=lambda n: n.seconds)
    return notes


_MD_LINE = re.compile(
    r"^\s*(?:[-*]\s*)?(?P<tc>\d{1,2}:\d{2}(?::\d{2})?(?:[;:.]\d+)?)\s*[-:]?\s*(?P<text>.*)$"
)


def parse_markdown_notes(path, frame_rate: float = DEFAULT_FRAME_RATE) -> List[Note]:
    """Parse Markdown or plain-text notes, one timecoded note per line.

    Recognizes lines like ``00:01:23:12 tighten this gap`` or
    ``- 01:23 - music drop here``, with an optional bullet or dash.
    """
    notes: List[Note] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        match = _MD_LINE.match(line)
        if not match:
            continue
        try:
            seconds = parse_timecode(match.group("tc"), frame_rate)
        except ValueError:
            continue
        notes.append(
            Note(seconds=seconds, text=match.group("text").strip(), timecode=match.group("tc"))
        )
    notes.sort(key=lambda n: n.seconds)
    return notes


def _first(item: dict, *keys: str):
    """Return the first non-empty value among the given keys."""
    for key in keys:
        value = item.get(key)
        if value not in (None, ""):
            return value
    return None