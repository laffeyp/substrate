# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Scores a confidence against what came true, under one of three proper rules or a caller's own."""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Protocol

from msgspec import Struct

from .exceptions import ScoringError


class Prediction(Struct, frozen=True):
    claim: str
    confidence: float

    def __post_init__(self) -> None:
        _refuse_unless_probability("confidence", self.confidence)


class Outcome(Struct, frozen=True):
    claim: str
    value: float

    def __post_init__(self) -> None:
        _refuse_unless_probability("value", self.value)


class ScoringRule(Protocol):
    @property
    def name(self) -> str: ...

    def score(self, prediction: Prediction, outcome: Outcome) -> float: ...


class BrierScore:
    name = "brier"

    def score(self, prediction: Prediction, outcome: Outcome) -> float:
        return (prediction.confidence - outcome.value) ** 2


class LogLossScore:
    name = "log_loss"

    def __init__(self, epsilon: float = 1e-6) -> None:
        self._epsilon = epsilon

    def score(self, prediction: Prediction, outcome: Outcome) -> float:
        inside = min(max(prediction.confidence, self._epsilon), 1.0 - self._epsilon)
        return -(outcome.value * math.log(inside) + (1.0 - outcome.value) * math.log(1.0 - inside))


class SphericalScore:
    name = "spherical"

    def score(self, prediction: Prediction, outcome: Outcome) -> float:
        confidence, value = prediction.confidence, outcome.value
        agreement = confidence * value + (1.0 - confidence) * (1.0 - value)
        return 1.0 - agreement / math.hypot(confidence, 1.0 - confidence)


SCORING_RULES: dict[str, Callable[[], ScoringRule]] = {
    BrierScore.name: BrierScore,
    LogLossScore.name: LogLossScore,
    SphericalScore.name: SphericalScore,
}


def select_scoring_rule(name: str) -> ScoringRule:
    key = name.strip().lower()
    if key not in SCORING_RULES:
        raise ScoringError(f"unknown scoring rule {name!r}; known: {', '.join(SCORING_RULES)}")
    return SCORING_RULES[key]()


def _refuse_unless_probability(name: str, value: float) -> None:
    if not 0.0 <= value <= 1.0:
        raise ScoringError(f"{name} must be in [0, 1]; got {value!r}")
