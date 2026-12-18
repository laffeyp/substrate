# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Emits a Grade computed from the last turn's bytes, and scores Grades under a scoring rule."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import Any

from msgspec import Struct

from substrate.models.model_call import Responder, ModelRequest
from substrate.examples.conversation.instruments.scoring import Outcome, Prediction, ScoringRule

_Factory = Callable[[], Any]


class Grade(Struct, frozen=True):
    claim: str
    prior_confidence: float
    observed_outcome: float
    round: int


def grader_factory(responder: Responder) -> _Factory:
    async def grade(inp: Any) -> AsyncIterator[Grade]:
        rnd = int(inp.get("round", 0)) if hasattr(inp, "get") else 0
        prior = inp.get("prior_turns", []) if hasattr(inp, "get") else []
        if not prior:
            return
        _ = await responder.respond(
            ModelRequest(prompt="grade the prior speaker's confidence claims")
        )
        last = prior[-1]
        h = sum(str(last["text"]).encode())
        confidence = ((h % 90) + 5) / 100.0
        outcome = float((h >> 1) & 1)
        yield Grade(
            claim=f"S{last['speaker']}-r{last['round']}",
            prior_confidence=confidence,
            observed_outcome=outcome,
            round=rnd,
        )

    return lambda: grade


def score_grades(grades: list[dict[str, Any]], rule: ScoringRule) -> dict[str, float]:
    losses: dict[str, float] = {}
    for g in grades:
        pred = Prediction(claim=str(g["claim"]), confidence=float(g["prior_confidence"]))
        out = Outcome(claim=str(g["claim"]), value=float(g["observed_outcome"]))
        losses[pred.claim] = rule.score(pred, out)
    return losses
