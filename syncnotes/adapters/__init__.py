"""DAW adapters.

The core of sync-notes is DAW-agnostic: it parses notes and emits neutral marker
data. Adapters translate that data into a specific DAW's scripting or file format.
Each adapter is intentionally thin and self-contained.
"""