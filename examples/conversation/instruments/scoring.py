# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Scores a confidence against what came true, under one of three proper scoring rules."""

from __future__ import annotations

import math
from collections.abc import Callable
from enum import StrEnum

from .exceptions import ScoringError

LOG_LOSS_MARGIN = 1e-6


class ScoringRule(StrEnum):
    BRIER = "brier"
    LOG_LOSS = "log_loss"
    SPHERICAL = "spherical"


def select_scoring_rule(name: str) -> ScoringRule:
    try:
        return ScoringRule(name.strip().lower())
    except ValueError as error:
        known = ", ".join(ScoringRule)
        raise ScoringError(f"unknown scoring rule {name!r}; known: {known}") from error


def calibration_loss(rule: ScoringRule, confidence: float, outcome: float) -> float:
    _refuse_unless_probability("confidence", confidence)
    _refuse_unless_probability("outcome", outcome)
    return _LOSSES[rule](confidence, outcome)


def _refuse_unless_probability(name: str, value: float) -> None:
    if not 0.0 <= value <= 1.0:
        raise ScoringError(f"{name} must be in [0, 1]; got {value!r}")


def _brier(confidence: float, outcome: float) -> float:
    return (confidence - outcome) ** 2


def _log_loss(confidence: float, outcome: float) -> float:
    inside = min(max(confidence, LOG_LOSS_MARGIN), 1.0 - LOG_LOSS_MARGIN)
    return -(outcome * math.log(inside) + (1.0 - outcome) * math.log(1.0 - inside))


def _spherical(confidence: float, outcome: float) -> float:
    agreement = confidence * outcome + (1.0 - confidence) * (1.0 - outcome)
    return 1.0 - agreement / math.hypot(confidence, 1.0 - confidence)


_LOSSES: dict[ScoringRule, Callable[[float, float], float]] = {
    ScoringRule.BRIER: _brier,
    ScoringRule.LOG_LOSS: _log_loss,
    ScoringRule.SPHERICAL: _spherical,
}
