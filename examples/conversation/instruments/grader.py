# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that grades each Turn from its bytes, and the loss of each speaker's Grades."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import AsyncIterator, Iterable, Mapping

from msgspec import Struct

from substrate import Producer, Topology, Trigger

from ..events import Turn
from .scoring import ScoringRule, calibration_loss


class Grade(Struct, frozen=True):
    speaker: int
    round: int
    prior_confidence: float
    observed_outcome: float


async def grade_turn(turn: Turn) -> AsyncIterator[Grade]:
    total = sum(turn.text.encode())
    yield Grade(
        speaker=turn.speaker,
        round=turn.round,
        prior_confidence=(total % 90 + 5) / 100.0,
        observed_outcome=float((total >> 1) & 1),
    )


class Grader(Topology):
    def __init__(self) -> None:
        grader = Producer(grade_turn, (Grade,), deterministic=True)
        super().__init__(
            producers=(grader,),
            triggers=(Trigger(on=Turn, start=grader, input=lambda context: context.event),),
        )


def losses_by_speaker(grades: Iterable[Grade], rule: ScoringRule) -> Mapping[int, list[float]]:
    losses: defaultdict[int, list[float]] = defaultdict(list)
    for grade in grades:
        loss = calibration_loss(rule, grade.prior_confidence, grade.observed_outcome)
        losses[grade.speaker].append(loss)
    return losses
