"""Command-line interface for sync-notes.

Usage::

    python -m syncnotes notes.json -o markers -f json,csv
    python -m sync-notes notes.csv --audio bounce.wav -f reaper
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

from .markers import to_csv, to_json
from .notes import load_notes
from .timecode import DEFAULT_FRAME_RATE


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sync-notes",
        description="Turn scattered review notes into timecode-synced DAW markers.",
    )
    parser.add_argument("notes", help="Path to a notes file (.json, .csv, .md, or .txt)")
    parser.add_argument(
        "-o",
        "--out",
        default="markers",
        help="Output file prefix, without extension (default: markers)",
    )
    parser.add_argument(
        "-f",
        "--format",
        default="json,csv",
        help="Comma-separated output formats: json, csv, reaper (default: json,csv)",
    )
    parser.add_argument(
        "--frame-rate",
        type=float,
        default=DEFAULT_FRAME_RATE,
        help="Frame rate for SMPTE timecodes (default: 24)",
    )
    parser.add_argument(
        "--audio",
        help="Optional audio file to transcribe locally and align notes against (requires Whisper)",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    notes = load_notes(args.notes, args.frame_rate)

    if args.audio:
        from .align import align_to_transcript
        from .transcribe import transcribe

        notes = align_to_transcript(notes, transcribe(args.audio))

    formats = [f.strip().lower() for f in args.format.split(",") if f.strip()]
    written = _write(notes, args.out, formats, args.frame_rate)

    print(f"sync-notes: {len(notes)} markers written to {', '.join(written)}")
    return 0


def _write(notes, out_prefix: str, formats: List[str], frame_rate: float) -> List[str]:
    prefix = Path(out_prefix)
    if prefix.parent and str(prefix.parent) not in (".", ""):
        prefix.parent.mkdir(parents=True, exist_ok=True)

    written: List[str] = []
    for fmt in formats:
        if fmt == "json":
            path = prefix.with_suffix(".json")
            path.write_text(to_json(notes, frame_rate), encoding="utf-8")
        elif fmt == "csv":
            path = prefix.with_suffix(".csv")
            path.write_text(to_csv(notes, frame_rate), encoding="utf-8")
        elif fmt == "reaper":
            path = prefix.with_suffix(".lua")
            path.write_text(to_reaper(notes, frame_rate), encoding="utf-8")
        else:
            raise SystemExit(f"unknown format: {fmt!r} (use json, csv, or reaper)")
        written.append(str(path))
    return written


def to_reaper(notes, frame_rate: float) -> str:
    from .markers import to_reaper as _to_reaper

    return _to_reaper(notes, frame_rate)


if __name__ == "__main__":
    sys.exit(main())