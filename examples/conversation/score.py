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
