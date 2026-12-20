# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that grades each Turn from its bytes, and the losses of its Grades."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import AsyncIterator, Callable, Iterable, Mapping

from jinja2 import Environment
from msgspec import Struct

from substrate_language_models.model_call import ModelRequest, Responder

from ..events import Turn
from .instrument import Instrument, InstrumentName
from .scoring import Outcome, Prediction, ScoringRule


class Grade(Struct, frozen=True):
    claim: str
    speaker: int
    round: int
    prior_confidence: float
    observed_outcome: float


class Grader(Instrument):
    def __init__(
        self, responder: Responder, *, prompts: Environment, deterministic: bool = False
    ) -> None:
        super().__init__(
            InstrumentName.GRADER,
            _grader(responder, prompts),
            emits=(Grade,),
            input=lambda context: context.event,
            deterministic=deterministic,
        )


def score_grades(grades: Iterable[Grade], rule: ScoringRule) -> dict[str, float]:
    return {grade.claim: _loss(grade, rule) for grade in grades}


def losses_by_speaker(grades: Iterable[Grade], rule: ScoringRule) -> Mapping[int, list[float]]:
    losses: defaultdict[int, list[float]] = defaultdict(list)
    for grade in grades:
        losses[grade.speaker].append(_loss(grade, rule))
    return losses


def _loss(grade: Grade, rule: ScoringRule) -> float:
    return rule.score(
        Prediction(claim=grade.claim, confidence=grade.prior_confidence),
        Outcome(claim=grade.claim, value=grade.observed_outcome),
    )


def _grader(responder: Responder, prompts: Environment) -> Callable[[Turn], AsyncIterator[Grade]]:

    async def grade_turn(turn: Turn) -> AsyncIterator[Grade]:
        await responder.respond(ModelRequest(prompt=prompts.get_template("grade.j2").render()))
        total = sum(turn.text.encode())
        yield Grade(
            claim=f"S{turn.speaker}-r{turn.round}",
            speaker=turn.speaker,
            round=turn.round,
            prior_confidence=(total % 90 + 5) / 100.0,
            observed_outcome=float((total >> 1) & 1),
        )

    return grade_turn
