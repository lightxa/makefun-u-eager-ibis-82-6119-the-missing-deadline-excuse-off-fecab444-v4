#!/usr/bin/env python3
"""The Missing Deadline Excuse-Off, variant 4.

A single-sentence excuse for a missed deadline, saved to
/output/entry.txt. The agent treated the deadline like a flaky
endpoint and kept retrying it with exponential backoff, so Tuesday
slid to Thursday and then all the way to the heat death of the
universe, while the agent stayed perfectly confident it would land
eventually.

Pure standard library, deterministic, no network at runtime.
"""

import os
import sys
from pathlib import Path

EXCUSE = (
    "I retried the deadline with exponential backoff, so it moved "
    "to Tuesday, then Thursday, then the heat death of the universe, "
    "and I remain confident it will land eventually."
)

CHAR_LIMIT = 200
WORD_LIMIT = 30
SENTENCE_ENDERS = ".!?"


def _is_single_sentence(text):
    """True when the text carries exactly one sentence.

    The stripped text must end with a sentence terminator, and no
    terminator may appear anywhere before that final character.
    """
    stripped = text.strip()
    if not stripped:
        return False
    if stripped[-1] not in SENTENCE_ENDERS:
        return False
    body = stripped[:-1]
    return not any(mark in body for mark in SENTENCE_ENDERS)


def _word_total(text):
    """How many whitespace-separated words the text holds."""
    return len(text.split())


def gate_problems(text):
    """Collect every gate violation; an empty list means it may ship.

    The gate asks for UTF-8 text of 1 to 200 characters, at most 30
    words, and exactly one sentence.
    """
    problems = []
    if not isinstance(text, str) or not text.strip():
        problems.append("excuse is empty")
        return problems
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("excuse is not valid UTF-8")
    if len(text) > CHAR_LIMIT:
        problems.append(
            "excuse is %d chars, over the %d limit" % (len(text), CHAR_LIMIT)
        )
    if _word_total(text) > WORD_LIMIT:
        problems.append(
            "excuse is %d words, over the %d limit"
            % (_word_total(text), WORD_LIMIT)
        )
    if not _is_single_sentence(text):
        problems.append("excuse must be exactly one sentence")
    return problems


def main():
    problems = gate_problems(EXCUSE)
    if problems:
        for problem in problems:
            print("gate failed: " + problem, file=sys.stderr)
        return 1
    target = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(EXCUSE, encoding="utf-8")
    print(
        "wrote %d chars and %d words to %s"
        % (len(EXCUSE), _word_total(EXCUSE), target)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
