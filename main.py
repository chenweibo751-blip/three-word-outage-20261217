#!/usr/bin/env python3
"""Write a three-word production outage alert to /output/entry.txt.
Revision: exactly three words carry the whole incident.

Exactly three words before the parenthesis, at most 140 characters.
The alert names the one tool every on-call engineer reaches for, and
the parenthetical reason reveals the Friday deploy deleted that very
tool to save disk space -- the rescue was removed by the incident.
"""

import os
from pathlib import Path

ENTRY = (
    "Rollback Button Missing (the Friday deploy deleted it to save "
    "disk space)"
)
MAX_CHARS = 140


def validate(entry: str) -> str:
    """Return the entry stripped, or raise if it breaks the rules.

    The gate wants UTF-8 text of 1 to 140 characters; the brief wants
    exactly three words before a brief parenthetical reason, on one
    line of printable text.
    """
    if not isinstance(entry, str):
        raise TypeError("entry must be a string")
    text = entry.strip()
    if not text:
        raise ValueError("entry is empty")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        raise ValueError("entry must be a single line of printable text")
    if "  " in text:
        raise ValueError("entry must not contain repeated spaces")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, limit is {MAX_CHARS}"
        )
    head, sep, reason = text.partition(" (")
    if not sep or not reason.endswith(")") or len(reason) < 3:
        raise ValueError("entry needs a parenthetical reason")
    if len(head.split()) != 3:
        raise ValueError("alert must be exactly three words")
    return text


def output_dir() -> Path:
    """Resolve where entry.txt should be written.

    An explicit MAKEFUN_OUTPUT_DIR wins, then the harness /output
    directory when it exists and is writable, and finally an output
    folder beside this file for local runs.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    harness_dir = Path("/output")
    if harness_dir.is_dir() and os.access(harness_dir, os.W_OK):
        return harness_dir
    return Path(__file__).resolve().parent / "output"


def main() -> None:
    """Validate the text, write it out, and print it."""
    line = validate(ENTRY)
    destination = output_dir()
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "entry.txt"
    # Re-validate right before writing so nothing unchecked reaches disk,
    # and pin the file mode so the grader can always read it back.
    line = validate(line)
    target.write_text(line + "\n", encoding="utf-8")
    try:
        target.chmod(0o644)
    except OSError:
        pass  # Some mounted filesystems refuse chmod; do not fail the entry.
    print(line)


if __name__ == "__main__":
    main()
