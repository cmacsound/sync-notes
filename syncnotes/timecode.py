"""Timecode parsing and formatting for sync-notes.

Timecode formats are ambiguous in the wild, so this module uses one documented
convention. Components are split on ``:`` and the trailing component may carry a
fraction or frames:

- ``12.5``         -> 12.5 seconds
- ``02:03``        -> MM:SS = 123 seconds
- ``01:02:03.500`` -> HH:MM:SS plus decimal seconds (a dot means a fraction)
- ``01:02:03;12``  -> HH:MM:SS plus 12 frames (a semicolon means frames)
- ``01:02:03:12``  -> HH:MM:SS:FF, 12 frames at ``frame_rate``

Frames are converted with an explicit ``frame_rate`` (default 24).
"""
from __future__ import annotations

DEFAULT_FRAME_RATE = 24.0


def parse_timecode(value, frame_rate: float = DEFAULT_FRAME_RATE) -> float:
    """Parse a timecode string or number into seconds (float)."""
    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()
    if not text:
        raise ValueError("empty timecode")

    parts = text.split(":")
    count = len(parts)

    if count == 1:
        return float(parts[0])
    if count == 2:
        return int(parts[0]) * 60 + _parse_seconds_component(parts[1], frame_rate)
    if count == 3:
        return (
            int(parts[0]) * 3600
            + int(parts[1]) * 60
            + _parse_seconds_component(parts[2], frame_rate)
        )
    if count == 4:
        frames = int(parts[3])
        if frames >= frame_rate:
            raise ValueError(
                f"frame value {frames} exceeds frame rate {frame_rate} in {value!r}"
            )
        return (
            int(parts[0]) * 3600
            + int(parts[1]) * 60
            + int(parts[2])
            + frames / frame_rate
        )
    raise ValueError(f"unrecognized timecode: {value!r}")


def _parse_seconds_component(component: str, frame_rate: float) -> float:
    """Parse a seconds slot that may carry a decimal fraction or frames."""
    if ";" in component:
        seconds, frames = component.split(";", 1)
        return int(seconds) + int(frames) / frame_rate
    if "." in component:
        return float(component)
    return int(component)


def format_timecode(
    seconds: float,
    frame_rate: float = DEFAULT_FRAME_RATE,
    style: str = "clock",
) -> str:
    """Format seconds as a timecode string.

    ``style`` is ``"clock"`` (HH:MM:SS.mmm) or ``"smpte"`` (HH:MM:SS:FF).
    """
    seconds = max(0.0, float(seconds))

    if style == "smpte":
        rate = int(round(frame_rate))
        whole = int(seconds)
        frames = int(round((seconds - whole) * rate))
        if frames == rate:
            whole += 1
            frames = 0
        hours, rem = divmod(whole, 3600)
        minutes, secs = divmod(rem, 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}:{frames:02d}"

    if style == "clock":
        total_ms = int(round(seconds * 1000))
        ms = total_ms % 1000
        total_s = total_ms // 1000
        secs = total_s % 60
        total_m = total_s // 60
        minutes = total_m % 60
        hours = total_m // 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{ms:03d}"

    raise ValueError(f"unknown style: {style!r} (use 'clock' or 'smpte')")