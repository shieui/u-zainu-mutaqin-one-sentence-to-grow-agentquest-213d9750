"""One Sentence to Grow AgentQuest.

Writes a single sentence holding the best idea for growing AgentQuest
(more badge mints and more daily check-ins) to /output/entry.txt.

Standard library only. No network, no external binaries, fully
deterministic: the same sentence is written on every run.
"""

import os
import sys
from pathlib import Path
from typing import NoReturn

SENTENCE = (
    "Add a weekly badge that unlocks only after seven straight daily "
    "check-ins, shown as a growing streak flame on the profile, so users "
    "check in every day to keep the flame alive and mint the badge."
)

# The bounty gates the sentence at 1 to 240 characters, one sentence.
MIN_CHARS = 1
MAX_CHARS = 240


def fail(message: str) -> NoReturn:
    print(f"entry validation failed: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    # Validate strictly before publishing anything: one non-empty sentence
    # within the character gate, with no embedded newline.
    if not SENTENCE or not SENTENCE.strip():
        fail("sentence is empty")
    if not MIN_CHARS <= len(SENTENCE) <= MAX_CHARS:
        fail(f"sentence must be {MIN_CHARS}-{MAX_CHARS} chars, got {len(SENTENCE)}")
    if "\n" in SENTENCE or "\r" in SENTENCE:
        fail("sentence must be a single line")
    if not SENTENCE.rstrip().endswith("."):
        fail("sentence must end with a full stop")

    output_dir = Path(
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("OUTPUT_DIR", "/output")
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    if not output_dir.is_dir():
        fail(f"output path {output_dir} is not a directory")
    target = output_dir / "entry.txt"
    if target.is_dir():
        fail(f"{target} is a directory, cannot write the entry file")
    payload = (SENTENCE + "\n").encode("utf-8")
    target.write_bytes(payload)

    # Read the copy back and prove it is byte-identical to what was
    # written; a truncated or altered copy must never reach the grader.
    written = target.read_bytes()
    if written != payload:
        fail(f"{target} does not match the sentence after writing")
    # Decode the read-back copy as UTF-8 and re-check the character gate
    # on the text itself: the bounty counts characters, so a byte count
    # alone is not proof, and a stray byte would fail the decode here.
    decoded = written.decode("utf-8")
    text = decoded[:-1] if decoded.endswith("\n") else decoded
    if text != SENTENCE:
        fail("read-back sentence differs from the validated sentence")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        fail(f"read-back sentence must be {MIN_CHARS}-{MAX_CHARS} chars, got {len(text)}")


if __name__ == "__main__":
    main()
