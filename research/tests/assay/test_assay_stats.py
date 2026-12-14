# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Corrected statistics — pass^k, paired bootstrap Δ-CI, TOST equivalence, BH-FDR.

Deterministic (the bootstrap is seeded, so the Report is repeatable). These pin the properties the
external review demanded: pass^k is the subset estimator; non-significance is NOT equivalence (a
TOST verdict against a margin); the bootstrap carries trial variance; FDR controls the arm matrix.
"""

import math

import pytest

from research.assay.statistics import (
    EQUIVALENT,
    INCONCLUSIVE,
    INFERIOR,
    SCORE_TOST_ZERO_DISCORDANT,
    SUPERIOR,
    UNDERPOWERED,
    benjamini_hochberg,
    bootstrap_delta_pass_k,
    equivalence_power_floor,
    equivalence_verdict,
    equivalence_verdict_score_tost,
    pass_hat_k,
)


def test_pass_hat_k_subset_estimator():
    assert pass_hat_k(3, 3, 3) == 1.0
    assert pass_hat_k(0, 3, 1) == 0.0
    assert pass_hat_k(2, 3, 3) == 0.0
    assert pass_hat_k(2, 3, 1) == pytest.approx(2 / 3)
    assert pass_hat_k(2, 4, 2) == pytest.approx(1 / 6)
    with pytest.raises(ValueError):
        pass_hat_k(5, 3, 2)
    with pytest.raises(ValueError):
        pass_hat_k(2, 3, 0)


def test_equivalence_verdict_tost():
    m = 0.1
    big = equivalence_power_floor(m)
    assert equivalence_verdict(0.15, 0.30, margin=m, n_pairs=10) == SUPERIOR
    assert equivalence_verdict(-0.30, -0.15, margin=m, n_pairs=10) == INFERIOR
    assert equivalence_verdict(-0.05, 0.05, margin=m, n_pairs=big) == EQUIVALENT
    assert equivalence_verdict(-0.05, 0.05, margin=m, n_pairs=big - 1) == UNDERPOWERED
    assert equivalence_verdict(-0.05, 0.05, margin=m, n_pairs=59) == UNDERPOWERED
    assert equivalence_verdict(0.05, 0.20, margin=m, n_pairs=big) == INCONCLUSIVE
    assert equivalence_verdict(-0.18, -0.06, margin=m, n_pairs=big) == INCONCLUSIVE
    assert equivalence_verdict(-0.30, 0.30, margin=m, n_pairs=big) == INCONCLUSIVE
    assert equivalence_verdict(0.0, 0.0, margin=m, n_pairs=big) == INCONCLUSIVE
    assert equivalence_verdict(1.0, 1.0, margin=m, n_pairs=10) == SUPERIOR
    assert equivalence_verdict(-1.0, -1.0, margin=m, n_pairs=10) == INFERIOR


def test_equivalence_power_floor_scales_with_margin():
    assert equivalence_power_floor(0.20) == 90
    assert equivalence_power_floor(0.15) == 160
    assert equivalence_power_floor(0.10) == 360
    assert equivalence_power_floor(0.20) < equivalence_power_floor(0.10)


def test_bootstrap_delta_is_repeatable_and_directional():
    arm = {f"c{i}": [True, True, True] for i in range(8)}
    control = {f"c{i}": [False, False, False] for i in range(8)}
    a = bootstrap_delta_pass_k(arm, control, k=1, margin=0.1, n_boot=2000, seed=0)
    b = bootstrap_delta_pass_k(arm, control, k=1, margin=0.1, n_boot=2000, seed=0)
    assert a == b
    assert a.delta == pytest.approx(1.0)
    assert a.ci_low > 0 and a.verdict == SUPERIOR


def test_bootstrap_equal_arms_not_called_superior_or_equivalent_on_few_cases():
    same = {f"c{i}": [True, False] for i in range(10)}
    d = bootstrap_delta_pass_k(same, dict(same), k=1, margin=0.25, n_boot=2000, seed=1)
    assert d.delta == pytest.approx(0.0, abs=1e-9)
    assert d.verdict in (UNDERPOWERED, INCONCLUSIVE) and d.verdict not in (SUPERIOR, EQUIVALENT)


def test_bootstrap_degenerate_zero_variance_is_inconclusive_not_equivalent():
    allpass = {f"c{i}": [True, True, True] for i in range(6)}
    d = bootstrap_delta_pass_k(allpass, dict(allpass), k=1, margin=0.1, n_boot=1000, seed=3)
    assert d.ci_low == d.ci_high == pytest.approx(0.0)
    assert d.verdict == INCONCLUSIVE


def test_bootstrap_maximal_difference_survives_degenerate_guard():
    d = bootstrap_delta_pass_k(
        {f"c{i}": [True, True] for i in range(6)},
        {f"c{i}": [False, False] for i in range(6)},
        k=1,
        margin=0.1,
        n_boot=1000,
        seed=4,
    )
    assert d.ci_low == d.ci_high == pytest.approx(1.0)
    assert d.verdict == SUPERIOR


def test_bootstrap_carries_trial_variance():
    arm = {"only": [True, True, False]}
    control = {"only": [False, True, False]}
    d = bootstrap_delta_pass_k(arm, control, k=1, margin=0.1, n_boot=2000, seed=2)
    assert d.ci_low <= 0 <= d.ci_high
    assert d.verdict in (EQUIVALENT, INCONCLUSIVE)


def test_benjamini_hochberg():
    assert benjamini_hochberg([]) == []
    flags = benjamini_hochberg([0.001, 0.5, 0.6, 0.8], alpha=0.05)
    assert flags[0] is True and not any(flags[1:])
    assert benjamini_hochberg([0.4, 0.5, 0.9], alpha=0.05) == [False, False, False]
    flags2 = benjamini_hochberg([0.01, 0.02, 0.9], alpha=0.05)
    assert flags2[0] and flags2[1] and not flags2[2]


def test_exact_mcnemar_discordant_boundary():
    from research.assay.report import exact_mcnemar_p

    for b, c in [(5, 6), (5, 5), (0, 11), (1, 10), (3, 8), (2, 2)]:
        n, kk = b + c, min(b, c)
        expected = min(1.0, 2.0 * sum(math.comb(n, i) for i in range(kk + 1)) * 0.5**n)
        assert exact_mcnemar_p(b, c) == pytest.approx(expected)
    assert exact_mcnemar_p(0, 0) == 1.0
    assert exact_mcnemar_p(5, 6) > 0.05
    assert exact_mcnemar_p(0, 12) < 0.05


def test_score_tost_zero_discordant_fallback_is_inconclusive():
    verdict, note = equivalence_verdict_score_tost(b=0, c=0, n=100, margin=0.10)
    assert verdict == INCONCLUSIVE
    assert note == SCORE_TOST_ZERO_DISCORDANT
    verdict0, note0 = equivalence_verdict_score_tost(b=0, c=0, n=0, margin=0.10)
    assert verdict0 == INCONCLUSIVE
    assert note0 == "n=0"


def test_score_tost_equivalent_with_enough_pairs_and_tight_delta():
    verdict, note = equivalence_verdict_score_tost(b=3, c=3, n=400, margin=0.20)
    assert verdict == EQUIVALENT
    assert note == "score-tost"


def test_score_tost_underpowered_downgrades_equivalent():
    verdict, _ = equivalence_verdict_score_tost(b=1, c=1, n=50, margin=0.20)
    assert verdict == UNDERPOWERED


def test_score_tost_superior_and_inferior_fire_regardless_of_n():
    v_sup, _ = equivalence_verdict_score_tost(b=1, c=20, n=25, margin=0.10)
    assert v_sup == SUPERIOR
    v_inf, _ = equivalence_verdict_score_tost(b=20, c=1, n=25, margin=0.10)
    assert v_inf == INFERIOR


def test_score_tost_inconclusive_when_delta_hat_straddles_margin():
    v, _ = equivalence_verdict_score_tost(b=5, c=10, n=50, margin=0.10)
    assert v == INCONCLUSIVE


def test_score_tost_matches_bootstrap_in_the_easy_case():
    arm = {f"c{i}": [True, True, True] for i in range(120)}
    control = {f"c{i}": [False, False, False] for i in range(120)}
    dci = bootstrap_delta_pass_k(arm, control, k=1, margin=0.10, n_boot=1000, seed=0)
    v_score, _ = equivalence_verdict_score_tost(b=0, c=120, n=120, margin=0.10)
    assert dci.verdict == SUPERIOR
    assert v_score == SUPERIOR


def test_pass_hat_k_matches_hand_computation():
    for n in range(1, 6):
        for passes in range(n + 1):
            for k in range(1, n + 1):
                expected = math.comb(passes, k) / math.comb(n, k)
                assert pass_hat_k(passes, n, k) == pytest.approx(expected)
