# sync-notes

Turn scattered review notes into timecode-synced DAW markers.

If you have ever struggled to identify where notes and feedback live across DMs,
messages, emails, Frame.io, Word documents, or Google Docs, this tool helps. It
parses notes from any of those sources into one normalized list, optionally
aligns them against a local transcription of the bounce, and emits timecode-synced
markers you can drop straight into a DAW.

The point: feedback becomes executable edit points instead of a document someone
has to re-read.

## What it does

- Parses review notes from JSON, CSV, Markdown, or plain text (one timecoded note per line)
- Normalizes timecodes (SMPTE frames, milliseconds, MM:SS, or bare seconds) into seconds
- Optionally transcribes a bounce locally with Whisper and snaps notes to the nearest word
- Exports markers as JSON, CSV, or a REAPER ReaScript (Lua)
- DAW-agnostic core. A REAPER adapter ships. Pro Tools (PTSL) is a documented, bring-your-own-license extension point

## Quick start

Requires Python 3.9 or newer. The core has no required dependencies.

```bash
git clone https://github.com/cmacsound/sync-notes.git
cd sync-notes
python -m syncnotes examples/notes.sample.json -o out/markers -f json,csv
```

This writes `out/markers.json` and `out/markers.csv`.

To generate a REAPER marker script:

```bash
python -m sync-notes examples/notes.sample.json -o out/markers -f reaper
```

To align notes against a bounce (requires Whisper):

```bash
pip install openai-whisper
python -m sync-notes examples/notes.sample.json --audio bounce.wav -f json
```

## Note formats

JSON:

```json
[
  {"timecode": "00:01:23:12", "text": "tighten this gap", "source": "frameio"},
  {"timecode": "01:45", "text": "music drop here", "tags": ["music"]}
]
```

CSV with a header row:

```csv
timecode,text,source,tags
00:01:23:12,tighten this gap,frameio,
01:45,music drop here,email,music
```

Markdown or plain text, one note per line:

```
00:01:23:12 - tighten this gap
- 01:45 - music drop here
```

## Timecode conventions

Timecode formats are ambiguous, so this tool uses one documented convention.
Components split on `:` and the trailing component may carry a fraction or frames:

| Input          | Meaning                              |
|----------------|--------------------------------------|
| `12.5`         | 12.5 seconds                         |
| `02:03`        | MM:SS = 123 seconds                  |
| `01:02:03.500` | HH:MM:SS plus decimal seconds        |
| `01:02:03;12`  | HH:MM:SS plus 12 frames              |
| `01:02:03:12`  | HH:MM:SS:FF, 12 frames at frame rate |

Frames convert using `--frame-rate` (default 24).

## Architecture

```
notes (json/csv/md)  ->  syncnotes.notes  ->  Note[]  ->  syncnotes.markers  ->  json / csv / reaper
                                   |
                          (optional) syncnotes.transcribe + syncnotes.align
```

The core is DAW-agnostic. Adapters in `syncnotes/adapters/` translate marker data
into a specific DAW. See [docs/architecture.md](docs/architecture.md) for the data
flow and the Pro Tools (PTSL) integration outline.

## Roadmap

- [ ] Validate the REAPER adapter against REAPER 6 and 7, add a region option
- [ ] Pro Tools (PTSL) adapter example under a user-supplied license
- [ ] Frame.io comment import
- [ ] Non-verbal sound detection (laughs, breaths) for performance sculpting
- [ ] Optional web UI

## Scope and disclaimer

This is an independent, clean-room tool. It is not affiliated with, endorsed by, or
derived from any employer or proprietary production system, and it does not
redistribute Avid Pro Tools SDK, REAPER, Frame.io, or Whisper code. Pro Tools is a
trademark of Avid Technology. REAPER is a trademark of Cockos. Whisper is a
trademark of OpenAI.

## License

MIT. See [LICENSE](LICENSE).