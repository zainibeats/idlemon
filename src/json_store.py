"""Atomic JSON file writes."""
import json
import os
from pathlib import Path


def write_json_atomic(path, data, indent=2, sort_keys=False):
    """Write data as JSON to path without leaving a half-written file.

    The JSON is written to a sibling temp file first and then moved into place
    with os.replace, which is atomic on the same filesystem.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_file = path.with_name(f"{path.name}.tmp")
    temp_file.write_text(
        json.dumps(data, indent=indent, sort_keys=sort_keys) + "\n",
        encoding="utf-8",
    )
    os.replace(temp_file, path)
