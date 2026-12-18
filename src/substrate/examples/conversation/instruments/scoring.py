# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines three proper scoring rules for confidence claims, and selects one by name."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from substrate.examples.conversation.instruments.exceptions import ScoringError


@dataclass(frozen=True)
class Prediction:
    claim: str
    confidence: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ScoringError(f"confidence must be in [0, 1]; got {self.confidence!r}")


@dataclass(frozen=True)
class Outcome:
    claim: str
    value: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.value <= 1.0:
            raise ScoringError(f"value must be in [0, 1]; got {self.value!r}")


@runtime_checkable
class ScoringRule(Protocol):
    @property
    def name(self) -> str: ...

    def score(self, prediction: Prediction, outcome: Outcome) -> float: ...


@dataclass(frozen=True)
class BrierScore:
    name: str = "brier"

    def score(self, prediction: Prediction, outcome: Outcome) -> float:
        diff = prediction.confidence - outcome.value
        return diff * diff


@dataclass(frozen=True)
class LogLossScore:
    name: str = "log_loss"
    epsilon: float = 1e-6

    def score(self, prediction: Prediction, outcome: Outcome) -> float:
        c = min(max(prediction.confidence, self.epsilon), 1.0 - self.epsilon)
        v = outcome.value
        return -(v * math.log(c) + (1.0 - v) * math.log(1.0 - c))


@dataclass(frozen=True)
class SphericalScore:
    name: str = "spherical"

    def score(self, prediction: Prediction, outcome: Outcome) -> float:
        p = prediction.confidence
        v = outcome.value
        reward = (p * v + (1.0 - p) * (1.0 - v)) / math.sqrt(p * p + (1.0 - p) * (1.0 - p))
        return 1.0 - reward


REGISTRY: dict[str, Callable[[], ScoringRule]] = {
    "brier": BrierScore,
    "log_loss": LogLossScore,
    "spherical": SphericalScore,
}


def select_scoring_rule(name: str) -> ScoringRule:
    key = name.strip().lower()
    if key not in REGISTRY:
        raise ScoringError(f"unknown scoring rule {name!r}; known: {sorted(REGISTRY)}")
    return REGISTRY[key]()
