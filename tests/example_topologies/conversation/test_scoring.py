# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the losses, the refusals, the names and the properness of the scoring rules."""

import math

import pytest

from example_topologies.conversation.instruments.exceptions import ScoringError
from example_topologies.conversation.instruments.scoring import (
    SCORING_RULES,
    BrierScore,
    LogLossScore,
    Outcome,
    Prediction,
    select_scoring_rule,
)

RULES = [rule() for rule in SCORING_RULES.values()]


def _loss(rule, confidence, value):
    return rule.score(Prediction("S1-r1", confidence), Outcome("S1-r1", value))


@pytest.mark.parametrize(
    ("confidence", "outcome", "loss"), [(1.0, 1.0, 0.0), (1.0, 0.0, 1.0), (0.7, 1.0, 0.09)]
)
def test_the_brier_loss_is_the_squared_error(confidence, outcome, loss):
    assert _loss(BrierScore(), confidence, outcome) == pytest.approx(loss)


@pytest.mark.parametrize("rule", RULES)
def test_certainty_that_comes_true_costs_nothing(rule):
    assert _loss(rule, 1.0, 1.0) == pytest.approx(0.0, abs=1e-5)


def test_the_log_loss_of_certainty_that_fails_is_large_and_finite():
    assert 10.0 < _loss(LogLossScore(), 1.0, 0.0) < 20.0


@pytest.mark.parametrize(
    ("confidence", "outcome", "named"), [(1.5, 1.0, "confidence"), (0.5, -0.1, "value")]
)
def test_a_number_outside_zero_to_one_is_refused(confidence, outcome, named):
    with pytest.raises(ScoringError, match=named):
        _loss(BrierScore(), confidence, outcome)


def test_the_log_loss_is_bounded_by_the_margin_it_is_given():
    assert _loss(LogLossScore(epsilon=0.5), 1.0, 0.0) == pytest.approx(math.log(2))


def test_a_rule_is_chosen_by_name_in_any_case():
    chosen = [select_scoring_rule(name).name for name in ("BRIER", "log_loss", " spherical ")]

    assert chosen == ["brier", "log_loss", "spherical"]


def test_an_unknown_rule_is_refused_with_the_known_ones():
    with pytest.raises(ScoringError, match="known: brier, log_loss, spherical"):
        select_scoring_rule("nonesuch")


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("chance", [0.2, 0.5, 0.8])
def test_no_report_beats_the_true_chance(rule, chance):
    def expected_loss(report):
        won, lost = (_loss(rule, report, outcome) for outcome in (1.0, 0.0))
        return chance * won + (1.0 - chance) * lost

    reports = [step / 20 for step in range(1, 20)]

    assert all(expected_loss(chance) <= expected_loss(report) + 1e-9 for report in reports)
