# Architecture

sync-notes is a small pipeline with a DAW-agnostic core and thin, pluggable adapters.

## Data flow

```
notes file (json / csv / md / txt)
        |
        v
syncnotes.notes.load_notes()  ->  list[Note]
        |                              (seconds, text, timecode, end, source, tags)
        |   optional: --audio
        +--> syncnotes.transcribe.transcribe()  ->  [{word, start, end}]
        +--> syncnotes.align.align_to_transcript()  ->  Note[] (snapped to words)
        |
        v
syncnotes.markers  ->  to_json() / to_csv() / to_reaper()
        |
        v
out files (json / csv / lua)
```

## Modules

- `timecode.py` - parse and format timecodes. One documented convention for the
  ambiguous world of timecode formats. Frames convert at an explicit frame rate.
- `notes.py` - the `Note` dataclass and parsers for JSON, CSV, and Markdown/text.
  Everything folds into a single normalized, time-sorted list.
- `markers.py` - neutral exporters (JSON, CSV) plus a dispatcher to the REAPER adapter.
- `transcribe.py` - optional local Whisper transcription. Not required for the core.
- `align.py` - snap note anchors to the nearest transcript word.
- `cli.py` - command-line entry point that wires the pipeline together.
- `adapters/` - DAW-specific output. Each adapter is thin and self-contained.

## Adapters

The core never imports a DAW. Adapters translate `Note` lists into a DAW's format.

- `adapters/reaper.py` - generates a Lua ReaScript that inserts project markers.
  Verify the marker API against your REAPER build.
- `adapters/protools_ptsl.py` - an intentional stub. It ships no Avid code. See below.

### Pro Tools (PTSL) integration outline

sync-notes deliberately does not bundle or redistribute the Avid Pro Tools SDK or
PTSL. To bridge to Pro Tools under your own license:

1. Produce marker data with the core (`Note[]`, or the JSON/CSV output).
2. In a PTSL script running inside your Pro Tools session, read that data and create
   track markers or clip group names at each `seconds` value.
3. Keep the PTSL code in your own repository or session, not in this project.

This keeps the public tool clean and puts the licensed integration where it belongs.

## Extension points

- Add a new notes parser in `notes.py` and register it in `load_notes()`.
- Add a new DAW adapter in `adapters/` and dispatch to it from `markers.py`.
- Swap the transcription backend in `transcribe.py` (for example, faster-whisper).