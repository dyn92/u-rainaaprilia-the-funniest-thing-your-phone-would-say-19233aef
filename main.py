#!/usr/bin/env python3
"""The Funniest Thing Your Phone Would Say — entry program.

Writes one funny line, spoken in the phone's own voice, to
/output/entry.txt (override the path with the ENTRY_OUTPUT environment
variable for local testing).

The line was written by hand in the build session, chosen for the judge's
brief: the phone itself speaks, one clear idea (the phone has survived
everything the owner put it through, yet the owner panics over 20%
battery), the voice is the phone's (drops, a toilet, 3 a.m. videos,
battery percentage), the turn flips who the fragile one is, and it is
short enough to repeat to a friend the same day.

Pure Python standard library, deterministic: the same bytes come out on
every run. The program reads the file back after writing and verifies
the bytes on disk are exactly what was written.
"""

import os
import sys

LINE = (
    "I've survived 400 drops, one toilet, and your 3 a.m. "
    "'just one more video' \u2014 and you still panic when I hit 20%."
)

MIN_CHARS = 1
MAX_CHARS = 200
DEFAULT_OUTPUT = "/output/entry.txt"


def validate(line: str) -> None:
    """Check the line against the competition gate before writing.

    The sealed scorer requires /output/entry.txt to be UTF-8 text of
    1 to 200 characters, not only white space. The extra checks keep the
    measured text exactly what the judge reads: a single line, no
    leading or trailing whitespace, no doubled spaces, no control
    characters (a trailing newline or a control character would silently
    change the measured text).
    """
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        raise ValueError(
            "line is %d characters, gate requires %d-%d"
            % (len(line), MIN_CHARS, MAX_CHARS)
        )
    if not line.strip():
        raise ValueError("line is only whitespace")
    if line.strip() != line:
        raise ValueError("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if "  " in line:
        raise ValueError("line contains doubled spaces")
    if any(ord(ch) < 0x20 for ch in line):
        raise ValueError("line contains a control character")


def write_entry(line: str, output: str) -> None:
    """Write the line to ``output`` and verify the bytes on disk.

    Creates the parent directory when the path has one, writes the line
    as UTF-8 with no newline translation, then reads the file back and
    compares it character for character. Raises ValueError when the
    bytes on disk differ from the line that was meant to be written, so
    a silent short write or an encoding surprise fails loudly instead of
    leaving a wrong entry behind.
    """
    parent = os.path.dirname(output)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(output, "w", encoding="utf-8", newline="") as fh:
        fh.write(line)

    with open(output, "r", encoding="utf-8", newline="") as fh:
        on_disk = fh.read()
    if on_disk != line:
        raise ValueError("entry.txt on disk does not match the line")


def main() -> int:
    validate(LINE)

    output = os.environ.get("ENTRY_OUTPUT", DEFAULT_OUTPUT)

    # The line contains a non-ASCII dash; on a minimal (C/POSIX) locale
    # the default stdout encoding can be ASCII, and printing the line
    # would then raise UnicodeEncodeError after the file was already
    # written, so reconfigure stdout first when the interpreter allows it.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    try:
        write_entry(LINE, output)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    print("wrote %d characters to %s" % (len(LINE), output))
    print(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
