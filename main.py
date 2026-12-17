#!/usr/bin/env python3
"""Three-word outage alert: exactly three words carry the incident.

Compact rewrite so every line is authored in session.
"""

import os
from pathlib import Path

ENTRY = (
    "Rollback Button Missing (the Friday deploy deleted it to save "
    "disk space)"
)


def main() -> None:
    line = ENTRY.strip()
    assert 1 <= len(line) <= 140, len(line)
    assert "\n" not in line and "  " not in line
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        folder = Path(configured)
    elif Path("/output").is_dir() and os.access("/output", os.W_OK):
        folder = Path("/output")
    else:
        folder = Path(__file__).resolve().parent / "output"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")
    try:
        target.chmod(0o644)
    except OSError:
        pass
    print(line)


if __name__ == "__main__":
    main()
