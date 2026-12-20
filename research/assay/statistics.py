# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Assay statistics: pass^k, a paired bootstrap interval, equivalence verdicts and BH-FDR."""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from statistics import NormalDist

SCORE_TOST = "score-tost"
SCORE_TOST_ZERO_DISCORDANT = "zero_discordant"

type Trials = Sequence[bool]


class Equivalence(StrEnum):
    SUPERIOR = "superior"
    EQUIVALENT = "equivalent"
    INFERIOR = "inferior"
    INCONCLUSIVE = "inconclusive"
    UNDERPOWERED = "underpowered"


@dataclass(frozen=True)
class DeltaCI:
    delta: float
    ci_low: float
    ci_high: float
    p_two_sided: float
    verdict: Equivalence
    n_cases: int
    k: int
    n_boot: int
    margin: float


def pass_hat_k(passes: int, trials: int, k: int) -> float:
    if not (1 <= k <= trials) or not (0 <= passes <= trials):
        raise ValueError(
            f"need 1<=k<=trials and 0<=passes<=trials; got passes={passes} k={k} trials={trials}"
        )
    return math.comb(passes, k) / math.comb(trials, k)


def equivalence_power_floor(margin: float) -> int:
    if margin <= 0:
        return 10**9
    return math.ceil(3.6 / (margin * margin))


def bootstrap_delta_pass_k(
    arm_by_case: Mapping[str, Trials],
    control_by_case: Mapping[str, Trials],
    *,
    k: int,
    margin: float,
    n_boot: int = 5000,
    alpha: float = 0.05,
    seed: int = 0,
) -> DeltaCI:
    cases = sorted(set(arm_by_case) & set(control_by_case))
    if not cases:
        return DeltaCI(0.0, 0.0, 0.0, 1.0, Equivalence.INCONCLUSIVE, 0, k, n_boot, margin)
    pairs = [(arm_by_case[case], control_by_case[case]) for case in cases]
    deltas = _resampled_deltas(pairs, k=k, n_boot=n_boot, seed=seed)
    ci_low, ci_high = _interval(deltas, alpha)
    tost_low, tost_high = _interval(deltas, 2 * alpha)
    return DeltaCI(
        delta=sum(_pass_rate(arm, k) - _pass_rate(control, k) for arm, control in pairs)
        / len(pairs),
        ci_low=ci_low,
        ci_high=ci_high,
        p_two_sided=_p_two_sided(deltas),
        verdict=equivalence_verdict(tost_low, tost_high, margin=margin, n_pairs=len(pairs)),
        n_cases=len(pairs),
        k=k,
        n_boot=n_boot,
        margin=margin,
    )


def _resampled_deltas(
    pairs: Sequence[tuple[Trials, Trials]], *, k: int, n_boot: int, seed: int
) -> list[float]:
    rng = random.Random(seed)  # noqa: S311 — a seeded bootstrap must be reproducible, not secret
    deltas: list[float] = []
    for _ in range(n_boot):
        picked = [rng.choice(pairs) for _ in pairs]
        total = 0.0
        for arm, control in picked:
            total += _pass_rate(_resample(arm, rng), k) - _pass_rate(_resample(control, rng), k)
        deltas.append(total / len(pairs))
    return sorted(deltas)


def _resample(trials: Trials, rng: random.Random) -> list[bool]:
    return [rng.choice(trials) for _ in trials]


def _pass_rate(trials: Trials, k: int) -> float:
    if not trials:
        return 0.0
    return pass_hat_k(sum(trials), len(trials), min(k, len(trials)))


def _interval(ordered: Sequence[float], alpha: float) -> tuple[float, float]:
    count = len(ordered)
    low = max(0, int((alpha / 2) * count))
    high = min(count - 1, int((1 - alpha / 2) * count))
    return ordered[low], ordered[high]


def _p_two_sided(deltas: Sequence[float]) -> float:
    at_most_zero = sum(1 for delta in deltas if delta <= 0) / len(deltas)
    at_least_zero = sum(1 for delta in deltas if delta >= 0) / len(deltas)
    return min(1.0, 2 * min(at_most_zero, at_least_zero))


def equivalence_verdict(
    ci_low: float, ci_high: float, *, margin: float, n_pairs: int
) -> Equivalence:
    if ci_low >= margin:
        return Equivalence.SUPERIOR
    if ci_high <= -margin:
        return Equivalence.INFERIOR
    if -margin <= ci_low and ci_high <= margin and ci_low != ci_high:
        return _tie_verdict(margin=margin, n_pairs=n_pairs)
    return Equivalence.INCONCLUSIVE


def _tie_verdict(*, margin: float, n_pairs: int) -> Equivalence:
    if n_pairs < equivalence_power_floor(margin):
        return Equivalence.UNDERPOWERED
    return Equivalence.EQUIVALENT


def equivalence_verdict_score_tost(
    b: int, c: int, n: int, *, margin: float, alpha: float = 0.05
) -> tuple[Equivalence, str]:
    if n <= 0:
        return (Equivalence.INCONCLUSIVE, "n=0")
    if b + c == 0:
        return (Equivalence.INCONCLUSIVE, SCORE_TOST_ZERO_DISCORDANT)
    critical = NormalDist().inv_cdf(1.0 - alpha)
    above = _score_z(b, c, n, margin)
    below = _score_z(b, c, n, -margin)
    is_under_margin = above < -critical
    is_over_margin = below > critical
    if is_under_margin and is_over_margin:
        verdict = _tie_verdict(margin=margin, n_pairs=n)
    elif not is_under_margin and above > critical:
        verdict = Equivalence.SUPERIOR
    elif not is_over_margin and below < -critical:
        verdict = Equivalence.INFERIOR
    else:
        verdict = Equivalence.INCONCLUSIVE
    return (verdict, SCORE_TOST)


def _score_z(b: int, c: int, n: int, delta: float) -> float:
    phi = _restricted_mle_phi(b, c, n, delta)
    variance = (2.0 * phi + delta - delta * delta) / n
    if variance <= 0.0:
        return 0.0
    return ((c - b) / n - delta) / math.sqrt(variance)


def _restricted_mle_phi(b: int, c: int, n: int, delta: float) -> float:
    concordant = n - b - c
    low = max(1e-12, -delta + 1e-12)
    high = (1.0 - delta) / 2.0 - 1e-12
    if high <= low:
        return max(low, min(high, 0.0))

    def score(phi: float) -> float:
        return b / phi + c / (phi + delta) - 2.0 * concordant / (1.0 - 2.0 * phi - delta)

    if score(low) <= 0.0:
        return low
    if score(high) >= 0.0:
        return high
    return _root_of_falling(score, low, high)


def _root_of_falling(score: Callable[[float], float], low: float, high: float) -> float:
    for _ in range(100):
        middle = 0.5 * (low + high)
        value = score(middle)
        if abs(value) < 1e-12 or (high - low) < 1e-14:
            return middle
        if value > 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def benjamini_hochberg(pvalues: Sequence[float], *, alpha: float = 0.05) -> list[bool]:
    count = len(pvalues)
    order = sorted(range(count), key=lambda index: pvalues[index])
    last_rejected = max(
        (
            rank
            for rank, index in enumerate(order, start=1)
            if pvalues[index] <= alpha * rank / count
        ),
        default=0,
    )
    rejected = set(order[:last_rejected])
    return [index in rejected for index in range(count)]
