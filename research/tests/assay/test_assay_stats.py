# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the assay statistics: pass^k, the bootstrap interval, equivalence verdicts and BH-FDR."""

import math

import pytest

from research.assay.report import exact_mcnemar_p
from research.assay.statistics import (
    SCORE_TOST,
    SCORE_TOST_ZERO_DISCORDANT,
    Equivalence,
    benjamini_hochberg,
    bootstrap_delta_pass_k,
    equivalence_power_floor,
    equivalence_verdict,
    equivalence_verdict_score_tost,
    pass_hat_k,
)

MARGIN = 0.1
FLOOR = equivalence_power_floor(MARGIN)


def _cases(count, trials):
    return {f"c{i}": trials for i in range(count)}


@pytest.mark.parametrize(
    ("passes", "trials", "k", "expected"),
    [(3, 3, 3, 1.0), (0, 3, 1, 0.0), (2, 3, 3, 0.0), (2, 3, 1, 2 / 3), (2, 4, 2, 1 / 6)],
)
def test_pass_hat_k_counts_the_subsets_that_pass(passes, trials, k, expected):
    result = pass_hat_k(passes, trials, k)
    if expected in (0.0, 1.0):
        assert result == expected
    else:
        assert result == pytest.approx(expected)


@pytest.mark.parametrize(("passes", "trials", "k"), [(5, 3, 2), (2, 3, 0)])
def test_pass_hat_k_refuses_numbers_that_no_run_gives(passes, trials, k):
    with pytest.raises(ValueError, match="need 1<=k<=trials"):
        pass_hat_k(passes, trials, k)


def test_pass_hat_k_matches_hand_computation():
    for n in range(1, 6):
        for passes in range(n + 1):
            for k in range(1, n + 1):
                expected = math.comb(passes, k) / math.comb(n, k)
                assert pass_hat_k(passes, n, k) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("low", "high", "n_pairs", "expected"),
    [
        (0.15, 0.30, 10, Equivalence.SUPERIOR),
        (-0.30, -0.15, 10, Equivalence.INFERIOR),
        (-0.05, 0.05, FLOOR, Equivalence.EQUIVALENT),
        (-0.05, 0.05, FLOOR - 1, Equivalence.UNDERPOWERED),
        (-0.05, 0.05, 59, Equivalence.UNDERPOWERED),
        (0.05, 0.20, FLOOR, Equivalence.INCONCLUSIVE),
        (-0.18, -0.06, FLOOR, Equivalence.INCONCLUSIVE),
        (-0.30, 0.30, FLOOR, Equivalence.INCONCLUSIVE),
        (0.0, 0.0, FLOOR, Equivalence.INCONCLUSIVE),
        (1.0, 1.0, 10, Equivalence.SUPERIOR),
        (-1.0, -1.0, 10, Equivalence.INFERIOR),
    ],
)
def test_an_interval_is_read_against_the_margin(low, high, n_pairs, expected):
    assert equivalence_verdict(low, high, margin=MARGIN, n_pairs=n_pairs) is expected


@pytest.mark.parametrize(("margin", "floor"), [(0.20, 90), (0.15, 160), (0.10, 360)])
def test_a_smaller_margin_needs_more_pairs(margin, floor):
    assert equivalence_power_floor(margin) == floor


def test_the_power_floor_increases_when_the_margin_is_halved():
    assert equivalence_power_floor(0.20) < equivalence_power_floor(0.10)


def test_bootstrap_delta_is_repeatable():
    arm, control = _cases(8, [True, True, True]), _cases(8, [False, False, False])

    first = bootstrap_delta_pass_k(arm, control, k=1, margin=MARGIN, n_boot=2000, seed=0)
    second = bootstrap_delta_pass_k(arm, control, k=1, margin=MARGIN, n_boot=2000, seed=0)

    assert first == second
    assert first.delta == pytest.approx(1.0)
    assert first.ci_low > 0
    assert first.verdict is Equivalence.SUPERIOR


def test_bootstrap_draws_the_numbers_it_drew_when_the_reports_were_written():
    arm = {"a": [True, False, True], "b": [False, True], "c": [True, True]}
    control = {"a": [False, False, True], "b": [False, False], "c": [True, False]}

    delta = bootstrap_delta_pass_k(arm, control, k=1, margin=MARGIN, n_boot=500, seed=7)

    assert (delta.delta, delta.ci_low, delta.ci_high, delta.p_two_sided) == pytest.approx(
        (4 / 9, 0.0, 5 / 6, 0.08)
    )


def test_an_arm_that_always_passes_where_the_control_fails_is_superior():
    arm, control = _cases(6, [True, True]), _cases(6, [False, False])

    delta = bootstrap_delta_pass_k(arm, control, k=1, margin=MARGIN, n_boot=1000, seed=4)

    assert delta.delta == delta.ci_low == delta.ci_high == pytest.approx(1.0)
    assert delta.verdict is Equivalence.SUPERIOR


def test_equal_arms_are_not_called_equivalent_on_few_cases():
    same = _cases(10, [True, False])

    delta = bootstrap_delta_pass_k(same, dict(same), k=1, margin=0.25, n_boot=2000, seed=1)

    assert delta.delta == pytest.approx(0.0, abs=1e-9)
    assert delta.verdict in (Equivalence.UNDERPOWERED, Equivalence.INCONCLUSIVE)
    assert delta.verdict not in (Equivalence.SUPERIOR, Equivalence.EQUIVALENT)


def test_an_interval_of_no_width_is_inconclusive():
    same = _cases(6, [True, True, True])

    delta = bootstrap_delta_pass_k(same, dict(same), k=1, margin=MARGIN, n_boot=1000, seed=3)

    assert delta.ci_low == delta.ci_high == pytest.approx(0.0)
    assert delta.verdict is Equivalence.INCONCLUSIVE


def test_bootstrap_carries_trial_variance():
    arm, control = {"only": [True, True, False]}, {"only": [False, True, False]}

    delta = bootstrap_delta_pass_k(arm, control, k=1, margin=MARGIN, n_boot=2000, seed=2)

    assert delta.ci_low <= 0 <= delta.ci_high
    assert delta.verdict in (Equivalence.EQUIVALENT, Equivalence.INCONCLUSIVE)


@pytest.mark.parametrize(
    ("pvalues", "rejected"),
    [
        ([], []),
        ([0.001, 0.5, 0.6, 0.8], [True, False, False, False]),
        ([0.4, 0.5, 0.9], [False, False, False]),
        ([0.01, 0.02, 0.9], [True, True, False]),
        ([0.9, 0.04, 0.03], [False, False, False]),
    ],
)
def test_benjamini_hochberg_rejects_up_to_the_last_small_enough(pvalues, rejected):
    assert benjamini_hochberg(pvalues, alpha=0.05) == rejected


@pytest.mark.parametrize(("b", "c"), [(5, 6), (5, 5), (0, 11), (1, 10), (3, 8), (2, 2)])
def test_exact_mcnemar_sums_the_smaller_tail(b, c):
    tail = sum(math.comb(b + c, i) for i in range(min(b, c) + 1))

    assert exact_mcnemar_p(b, c) == pytest.approx(min(1.0, 2.0 * tail * 0.5 ** (b + c)))


def test_exact_mcnemar_needs_enough_pairs_that_differ():
    assert exact_mcnemar_p(0, 0) == 1.0
    assert exact_mcnemar_p(5, 6) > 0.05
    assert exact_mcnemar_p(0, 12) < 0.05


@pytest.mark.parametrize(("n", "note"), [(100, SCORE_TOST_ZERO_DISCORDANT), (0, "n=0")])
def test_the_score_test_says_nothing_without_a_pair_that_differs(n, note):
    verdict = equivalence_verdict_score_tost(b=0, c=0, n=n, margin=MARGIN)

    assert verdict == (Equivalence.INCONCLUSIVE, note)


@pytest.mark.parametrize(
    ("b", "c", "n", "margin", "expected"),
    [
        (3, 3, 400, 0.20, Equivalence.EQUIVALENT),
        (1, 1, 50, 0.20, Equivalence.UNDERPOWERED),
        (1, 20, 25, 0.10, Equivalence.SUPERIOR),
        (20, 1, 25, 0.10, Equivalence.INFERIOR),
        (5, 10, 50, 0.10, Equivalence.INCONCLUSIVE),
    ],
)
def test_the_score_test_gives_its_verdict(b, c, n, margin, expected):
    assert equivalence_verdict_score_tost(b, c, n, margin=margin) == (expected, SCORE_TOST)


def test_the_score_test_matches_the_bootstrap_in_the_easy_case():
    arm, control = _cases(120, [True, True, True]), _cases(120, [False, False, False])

    by_bootstrap = bootstrap_delta_pass_k(arm, control, k=1, margin=MARGIN, n_boot=1000, seed=0)
    by_score, _ = equivalence_verdict_score_tost(b=0, c=120, n=120, margin=MARGIN)

    assert by_bootstrap.verdict is by_score is Equivalence.SUPERIOR
