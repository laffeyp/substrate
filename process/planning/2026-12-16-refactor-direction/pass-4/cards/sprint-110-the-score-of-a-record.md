---
id: 110
status: pending
phase: 4
pass_kind: functional
---

# Sprint 110 — a record's Grades are scored from the command line

## scope

`examples/conversation/score.py` is created. `python -m examples.conversation.score RECORD` prints each speaker's mean loss under one scoring rule, and refuses a record without Grades, a malformed Grade and an unknown rule, each with its reason.

## prerequisites

- 107 (creates `Grade` and `losses_by_speaker`)
- 109 (finishes the package the module stands in)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/conversation/score.py`
- `examples/conversation/instruments/grader.py`, as card 107 creates it
- `examples/conversation/instruments/scoring.py`, as card 104 creates it

## signal contract

### Emits

- none; the module reads a record

### Consumes

- the files under `context_files`

### Invariants

- Standard output holds the result; a refusal goes to standard error.

## artifact contract

### Files created

- `examples/conversation/score.py`

### Files modified

- none

### Edits

**`examples/conversation/score.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Scores the Grades of a run record and prints each speaker's mean loss; lower is better.

Usage:
    python -m examples.conversation.score RECORD [--rule brier|log_loss|spherical]

RECORD is the folder of a conversation that ran with its grader. `--rule` is `brier` if left out.
"""

from __future__ import annotations

import sys
from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path
from statistics import fmean

import msgspec

from substrate import read_record

from .instruments import (
    Grade,
    ScoringError,
    ScoringRule,
    losses_by_speaker,
    select_scoring_rule,
)


def recorded_grades(record: Path) -> list[Grade]:
    payloads = [
        frame["payload"] for frame in read_record(record) if frame["kind"] == Grade.__name__
    ]
    if not payloads:
        raise ScoringError(f"no Grade events in {record}; run a conversation with its grader")
    try:
        return msgspec.convert(payloads, list[Grade])
    except msgspec.ValidationError as error:
        raise ScoringError(f"a Grade in {record} is malformed: {error}") from error


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m examples.conversation.score")
    parser.add_argument("record", type=Path, help="the folder of the run record")
    parser.add_argument("--rule", default=ScoringRule.BRIER.value, help=", ".join(ScoringRule))
    arguments = parser.parse_args(argv)
    try:
        rule = select_scoring_rule(arguments.rule)
        losses = losses_by_speaker(recorded_grades(arguments.record), rule)
    except ScoringError as error:
        parser.error(str(error))
    print(f"calibration loss ({rule}, lower is better):")
    for speaker, speaker_losses in sorted(losses.items()):
        print(f"  S{speaker}: mean={fmean(speaker_losses):.4f}  n={len(speaker_losses)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

### Content assertions

- `sh -c '! uv run --locked --extra dev --python 3.12 python -m examples.conversation.score src/substrate/examples/debate/records/ci_mode.record'`
- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.conversation.score src/substrate/examples/debate/records/ci_mode.record 2>&1 | grep -q "no Grade events in"'`
- `sh -c '! grep -nE "substrate.cli|import click|BLE001" examples/conversation/score.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation/score.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation/score.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation/score.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation/score.py` returns 0

## observation contract

Card 115 observes what the command prints and how it refuses.

## rules

- 12: `argparse`, which every example's command line uses, and `statistics.fmean`.
- 16: a Grade from a record is checked once, as it is read, and is a `Grade` from there on.
- 18: the record and the process stay here; the scoring is in `instruments/`.
- 19: the two `except Exception` of the old command are gone. One error, `ScoringError`, is caught, and its text is told to the person who ran the command.

## done criteria

The command prints a mean loss for each speaker of a graded record.

## notes

A refusal ends with exit code 2, argparse's own code for a wrong argument, printed by `parser.error`. The old command, built with click, ended with 64. A folder that holds no record has no Grades and is refused in the same words.

The module is only run, so the package's face does not name it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 115.
- [x] One file, one concept.
