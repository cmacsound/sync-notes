"""Pro Tools adapter (PTSL) - optional, bring your own license.

This module is intentionally a stub. It does NOT bundle or redistribute any Avid
Pro Tools SDK, PTSL, or related code. To use a Pro Tools bridge you must have
Pro Tools installed and a scripting environment (PTSL / Pro Tools SDK) under your
own agreement with Avid.

The core of sync-notes is DAW-agnostic. To wire Pro Tools:

1. Read the marker data produced by :mod:`syncnotes.markers` (or the parsed
   :class:`syncnotes.notes.Note` list directly).
2. From a PTSL script running inside Pro Tools, create track markers or clip
   group names at each ``seconds`` value.
3. Keep that PTSL code in your own repository or session, not here.

See ``docs/architecture.md`` for the integration outline.
"""
from __future__ import annotations

from typing import List

from ..notes import Note


class ProToolsAdapterNotConfigured(RuntimeError):
    """Raised because the Pro Tools adapter requires a user-supplied PTSL setup."""


def write_track_markers(notes: List[Note], *args, **kwargs):
    """Placeholder for a Pro Tools track-marker writer.

    Not implemented on purpose: it requires a licensed PTSL environment that this
    project does not ship. Implement it locally under your own Avid agreement.
    """
    raise ProToolsAdapterNotConfigured(
        "The Pro Tools (PTSL) adapter is not bundled. It requires your own Pro Tools "
        "installation and a licensed PTSL/scripting environment. Wire PTSL calls in a "
        "local script using the marker data from syncnotes.markers; see docs/architecture.md."
    )