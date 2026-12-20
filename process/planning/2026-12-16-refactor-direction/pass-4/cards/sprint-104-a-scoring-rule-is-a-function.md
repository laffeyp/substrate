---
id: 104
status: pending
phase: 4
pass_kind: functional
---

# Sprint 104 — a scoring rule is a function in a table

## scope

`examples/conversation/instruments/scoring.py` is created. It holds the three proper scoring rules as functions, the Enum that names them, the reading of a rule's name, and `calibration_loss`, which checks a confidence and an outcome and scores them.

## prerequisites

- 103 (creates the package and `ScoringError`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/instruments/scoring.py`
- `examples/conversation/instruments/__init__.py`, as card 103 creates it

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- Each rule gives the loss of the old class for the same two numbers: the Brier and log losses the same number, the spherical loss to within the rounding of its square root.

## artifact contract

### Files created

- `examples/conversation/instruments/scoring.py`

### Files modified

- `examples/conversation/instruments/__init__.py`

### Edits

**`examples/conversation/instruments/scoring.py`**, the whole new file:

```python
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
```

**`examples/conversation/instruments/__init__.py`**, the last three lines, as card 103 creates them. Old:

```python
from .exceptions import ScoringError

__all__ = ["ScoringError"]
```

New:

```python
from .exceptions import ScoringError
from .scoring import ScoringRule, select_scoring_rule

__all__ = ["ScoringError", "ScoringRule", "select_scoring_rule"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.instruments.scoring import ScoringRule, calibration_loss as loss; assert loss(ScoringRule.BRIER, 1.0, 0.0) == 1.0"`
- `sh -c '! grep -nE "dataclass|Protocol" examples/conversation/instruments/scoring.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation/instruments` returns 0

## observation contract

Card 111 observes the three rules, the refusals and the choice by name.

## rules

- 13: the rules are interchangeable behaviors, which is Strategy, in Python a table of functions.
- 15: the old rule classes held no state but a name and one constant, so they are functions.
- 16: the names are an Enum, and the name of a rule stands once.
- 19: a number outside [0, 1] and an unknown name are refused at once, and the cause is kept.

## done criteria

A caller scores two numbers with one call and a member of the Enum.

## notes

`Prediction` and `Outcome` go. Each carried a `claim` that no rule read, beside one number; `calibration_loss` takes the two numbers and makes the same two checks. The old `epsilon` was never given another value, so it is a constant.

`math.hypot(p, 1 - p)` takes the place of the square root the old spherical rule wrote out, `math.sqrt(p * p + (1.0 - p) * (1.0 - p))`, and rounds differently in the last place: over 303 pairs of numbers 41 losses differ, by 2.2e-16 at most.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 111.
- [x] Two files, one concept.
