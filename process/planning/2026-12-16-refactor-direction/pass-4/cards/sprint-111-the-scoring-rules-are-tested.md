---
id: 111
status: pending
phase: 4
pass_kind: observation
---

# Sprint 111 — the scoring rules are tested in their new form

## scope

`tests/examples/conversation/test_scoring.py` is created and takes the place of `test_instruments_scoring.py`, which is removed. It checks the losses of the three rules, the refusals, the choice by name and that each rule is proper.

## prerequisites

- 104 (creates `scoring.py`)
- 109 (finishes the package the module stands in)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_instruments_scoring.py`
- `examples/conversation/instruments/scoring.py`, as card 104 creates it

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked here.

## artifact contract

### Files created

- `tests/examples/conversation/test_scoring.py`

### Files modified

- `tests/examples/conversation/test_instruments_scoring.py`, removed

### Edits

**`tests/examples/conversation/test_scoring.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the losses, the refusals, the names and the properness of the scoring rules."""

import pytest

from examples.conversation.instruments.exceptions import ScoringError
from examples.conversation.instruments.scoring import (
    ScoringRule,
    calibration_loss,
    select_scoring_rule,
)


@pytest.mark.parametrize(
    ("confidence", "outcome", "loss"), [(1.0, 1.0, 0.0), (1.0, 0.0, 1.0), (0.7, 1.0, 0.09)]
)
def test_the_brier_loss_is_the_squared_error(confidence, outcome, loss):
    assert calibration_loss(ScoringRule.BRIER, confidence, outcome) == pytest.approx(loss)


@pytest.mark.parametrize("rule", list(ScoringRule))
def test_certainty_that_comes_true_costs_nothing(rule):
    assert calibration_loss(rule, 1.0, 1.0) == pytest.approx(0.0, abs=1e-5)


def test_the_log_loss_of_certainty_that_fails_is_large_and_finite():
    assert 10.0 < calibration_loss(ScoringRule.LOG_LOSS, 1.0, 0.0) < 20.0


@pytest.mark.parametrize(
    ("confidence", "outcome", "named"), [(1.5, 1.0, "confidence"), (0.5, -0.1, "outcome")]
)
def test_a_number_outside_zero_to_one_is_refused(confidence, outcome, named):
    with pytest.raises(ScoringError, match=named):
        calibration_loss(ScoringRule.BRIER, confidence, outcome)


def test_a_rule_is_chosen_by_name_in_any_case():
    assert [select_scoring_rule(name) for name in ("BRIER", "log_loss", " spherical ")] == list(
        ScoringRule
    )


def test_an_unknown_rule_is_refused_with_the_known_ones():
    with pytest.raises(ScoringError, match="known: brier, log_loss, spherical"):
        select_scoring_rule("nonesuch")


@pytest.mark.parametrize("rule", list(ScoringRule))
@pytest.mark.parametrize("chance", [0.2, 0.5, 0.8])
def test_no_report_beats_the_true_chance(rule, chance):
    def expected_loss(report):
        won, lost = (calibration_loss(rule, report, outcome) for outcome in (1.0, 0.0))
        return chance * won + (1.0 - chance) * lost

    reports = [step / 20 for step in range(1, 20)]

    assert all(expected_loss(chance) <= expected_loss(report) + 1e-9 for report in reports)
```

**`tests/examples/conversation/test_instruments_scoring.py`**: `git rm` the file.

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/conversation/test_scoring.py)" -eq 7'`
- `sh -c '! test -e tests/examples/conversation/test_instruments_scoring.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_scoring.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_scoring.py` returns 0

## observation contract

### Input fixtures

- Pairs of numbers, and names of rules.

### Expected output

- The losses and the two refusals the tests state.

## rules

- 21: each test checks one behavior of two public functions.

## done criteria

The seven tests pass, and the old file is gone.

## notes

The removal is the one `CHUNKS.md` orders: a test moves with its example (C12). Where each old test went: `test_brier_endpoints` to the first; `test_log_loss_and_spherical_calibrated_to_zero` to the second and third; `test_input_validation` to the fourth; `test_registry_and_selection` to the fifth and sixth; `test_rule_is_proper` to the seventh.

The old module stays until the closing group. The old golden-master test imports it and calls no rule of it, so once cards 112 and 115 are built too no test runs the old rules.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
