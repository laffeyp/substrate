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
