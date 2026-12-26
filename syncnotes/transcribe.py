"""Optional local transcription via Whisper (word-level timestamps).

Whisper is an optional dependency. The core of sync-notes works without it; this
module only powers the ``--audio`` alignment path.

Install with ``pip install openai-whisper`` (or use faster-whisper and adapt the
loader below). Transcription runs locally, so no audio leaves the machine.
"""
from __future__ import annotations

from typing import Dict, List


def transcribe(audio_path, model_name: str = "base") -> List[Dict]:
    """Transcribe an audio file to a list of ``{'word','start','end'}`` dicts.

    Raises ``RuntimeError`` with install instructions if Whisper is missing.
    """
    try:
        import whisper  # type: ignore
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError(
            "Transcription requires Whisper. Install with: pip install openai-whisper"
        ) from exc

    model = whisper.load_model(model_name)
    result = model.transcribe(str(audio_path), word_timestamps=True, verbose=False)

    words: List[Dict] = []
    for segment in result.get("segments", []):
        for word in segment.get("words", []):
            words.append(
                {
                    "word": (word.get("word") or "").strip(),
                    "start": word.get("start"),
                    "end": word.get("end"),
                }
            )
    return words