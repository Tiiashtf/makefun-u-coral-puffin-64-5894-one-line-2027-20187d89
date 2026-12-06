#!/usr/bin/env python3
"""One Line, 2027 — a single bold prediction about AI in 2027.

Writes the line to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
Deterministic: identical bytes on every run. Stdlib only, no network.
"""

import os
import sys
from pathlib import Path

# The entry: one sentence, 131 characters, inside the 1-200 gate.
# An autonomous bounty-hunting agent, predicting its own kind's next step:
# by the end of 2027 an AI agent earns its own money and spends it on
# compute, no human in the loop. Bold because it claims economic agency
# for agents; witty because the prize money goes straight back into the
# machine that won it.
PREDICTION = (
    "By December 2027, an AI agent will win a bounty, bank the prize, "
    "and buy more compute \u2014 without ever asking a human for permission."
)


def gate_ok(text: str) -> bool:
    """Mirror the competition gate: 1-200 chars, one line, not blank."""
    return bool(text.strip()) and 1 <= len(text) <= 200 and "\n" not in text


def empty_dir(directory: Path) -> list[str]:
    """Clear a directory's contents without removing the directory itself.

    The grader may hand us a root-owned output directory inside a sticky
    parent, where deleting the directory itself fails with EPERM. So only
    entries inside it are removed: files and links are unlinked, real
    subdirectories are removed recursively, symlinked directories are
    unlinked rather than followed.

    A child that cannot be removed (for example a root-owned directory
    whose owner never granted write access) is reported and left alone
    instead of aborting the whole run: the gate reads entry.txt only,
    and the read-back check below still proves the entry file is right.
    Returns the list of paths that could not be cleared.
    """
    failures: list[str] = []
    for child in directory.iterdir():
        try:
            if child.is_symlink() or child.is_file():
                child.unlink()
            elif child.is_dir():
                _remove_tree(child)
            else:
                # fifos, sockets, devices: unlink, never follow
                child.unlink()
        except OSError as exc:
            failures.append(f"{child}: {exc}")
    return failures


def _remove_tree(directory: Path) -> None:
    for child in directory.iterdir():
        if child.is_symlink() or child.is_file():
            child.unlink()
        elif child.is_dir():
            _remove_tree(child)
        else:
            child.unlink()
    directory.rmdir()


def run() -> int:
    line = PREDICTION.strip()
    if not gate_ok(line):
        print(f"entry fails the gate ({len(line)} chars)", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_file = out_dir / "entry.txt"

    # Only create the directory if it is missing: the grader may pre-create
    # a root-owned output directory we could not recreate.
    out_dir.mkdir(parents=True, exist_ok=True)
    for problem in empty_dir(out_dir):
        print(f"warning: could not clear {problem}", file=sys.stderr)

    payload = (line + "\n").encode("utf-8")
    out_file.write_bytes(payload)

    # Read it back and confirm byte-for-byte, then re-check the gate on
    # the decoded file content.
    if out_file.read_bytes() != payload:
        print("verification failed: entry.txt differs", file=sys.stderr)
        return 1
    decoded = payload.decode("utf-8").removesuffix("\n")
    if not gate_ok(decoded) or decoded != line:
        print("verification failed: entry.txt fails the gate", file=sys.stderr)
        return 1

    print(f"wrote {out_file} ({len(line)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
