# Skill: sync review notes into DAW markers

A generic agentic workflow for turning scattered review notes into timecode-synced
markers. This is an example skill; adapt it to your agent framework. It contains no
employer-specific logic and references only public tools.

## When to use

Use this skill when a user says any of:

- "Put these notes on the timeline"
- "Sync these review notes into markers"
- "Turn the feedback doc into timecoded markers"
- "Drop the client's notes into the DAW"

## Inputs

- A notes file or pasted text in any supported format (JSON, CSV, Markdown, plain text)
- Optional: a bounced audio file to align against
- Optional: target DAW (REAPER script, neutral JSON/CSV, or a Pro Tools session via the user's own PTSL setup)

## Workflow

1. Identify the notes source. If pasted text, save it to a `.md` or `.txt` file.
2. Run the parser to normalize notes into `Note` objects:
   `python -m syncnotes <notes> -o out/markers -f json,csv`
3. If the user provided audio and wants word-accurate placement, transcribe locally
   and align: add `--audio <bounce.wav>`. This requires Whisper and runs on-device.
4. Emit the target format:
   - REAPER: `-f reaper` produces a `.lua` ReaScript the user runs in REAPER.
   - Pro Tools: hand the JSON/CSV markers to the user's own PTSL script. Do not ship
     or request Avid SDK code; the Pro Tools bridge is the user's responsibility.
5. Report back: how many markers, the output paths, and any notes that had no
   parseable timecode.

## Guardrails

- Run transcription locally. Never upload source audio to a third-party service.
- Never ask for or store employer credentials, API keys, or session paths.
- For Pro Tools, emit neutral marker data and let the user wire their licensed PTSL
  environment. This skill does not bundle Avid code.
- Confirm the frame rate with the user before emitting SMPTE frame-accurate markers.