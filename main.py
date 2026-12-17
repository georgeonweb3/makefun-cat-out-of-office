"""Cat's Out-of-Office — make.fun entry (program/v1).

Writes one short funny line, the out-of-office auto-reply a cat sets
while its owner is on vacation, to /output/entry.txt. The sealed gate
requires UTF-8 text of 1 to 200 characters, not only white space.

I/O contract: reads /input if present (contents unused — the line is
fixed and deterministic), drains stdin if data is already available,
and accepts an optional argv[1] output path (file or directory) or an
OUTPUT_DIR environment override as fallbacks. No network, no randomness.
"""
import os
import select
import sys
from pathlib import Path

ENTRY = (
    "Auto-reply from the cat: my owner is on vacation, so your email "
    "has been marked read by my entire body, asleep across his "
    "keyboard. No further action will be taken."
)


def _drain_stdin() -> None:
    """Consume piped stdin if any is already waiting; never block."""
    try:
        if sys.stdin is not None and not sys.stdin.isatty():
            ready, _, _ = select.select([sys.stdin], [], [], 0)
            if ready:
                sys.stdin.read()
    except (OSError, ValueError):
        pass


def _output_path() -> Path:
    if len(sys.argv) > 1 and sys.argv[1]:
        target = Path(sys.argv[1])
        if target.suffix == ".txt":
            return target
        return target / "entry.txt"
    out_dir = os.environ.get("OUTPUT_DIR")
    if out_dir:
        return Path(out_dir) / "entry.txt"
    return Path("/output/entry.txt")


def main() -> None:
    # /input is part of the program/v1 contract; this entry's line is
    # fixed, so any input is read-and-ignored rather than required.
    # Revision (sweep root): the read receipt is the cat's whole body,
    # so output stays one deterministic line regardless of input.
    try:
        Path("/input").read_bytes()
    except OSError:
        pass
    _drain_stdin()

    text = ENTRY.strip()
    assert 1 <= len(text) <= 200, len(text)
    assert "\n" not in text
    assert text

    out = _output_path()
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    except OSError:
        # Last-resort fallback if /output is not writable locally.
        Path("entry.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
