# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Corrected statistics for the assay Report (external-review folds).

Replaces "collapse k trials to a boolean, feed McNemar, accept the null on non-significance" — which
under-propagates trial variance (crack 4) and treats non-significance as equivalence (crack 3) —
with the textbook instruments, applied to agent orchestration:

  - **pass^k** as the reliability estimand (tau-bench 2024): the probability that ALL k independent
    attempts pass, estimated from n trials as the unbiased subset ratio C(passes, k) / C(n, k). This
    is distinct from pass@k (which caps an oracle selector); pass^k measures consistency.
  - a PAIRED two-level bootstrap on the per-Case Δ-pass^k (resample Cases, then resample trials
    within each Case) — carrying the trial-level uncertainty the boolean collapse discarded.
  - an EQUIVALENCE verdict against a PRE-SPECIFIED margin by CI-inclusion (the percentile-bootstrap
    analogue of TOST, Lakens 2017 — NOT the Tango/Nam score-TOST the power analysis prefers; that
    score test is the upgrade owed before any equivalence claim actually runs). The CI is the
    bootstrap percentile interval, ~0.068 coverage error (the mild variant), not the Wald ~0.20. A
    non-significant result is NOT "no effect"; to claim equivalence the whole CI must sit inside
    ±margin, and a zero-width (all-identical) bootstrap is ruled INCONCLUSIVE, never equivalent.
  - Benjamini-Hochberg FDR across the arm matrix (Benjamini & Hochberg 1995) — raw per-arm p-values
    are uncorrected; BH is less conservative than Holm for many arms.

None of this is novel (Dietterich 1998; Lakens 2017; BH 1995; Miller, "Adding Error Bars to Evals,"
2024). The layer's contribution is importing it, not inventing it.
"""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass


def pass_hat_k(passes: int, trials: int, k: int) -> float:
    if not (1 <= k <= trials) or not (0 <= passes <= trials):
        raise ValueError(
            f"need 1<=k<=trials and 0<=passes<=trials; got passes={passes} k={k} trials={trials}"
        )
    return math.comb(passes, k) / math.comb(trials, k)


SUPERIOR = "superior"
EQUIVALENT = "equivalent"
INFERIOR = "inferior"
INCONCLUSIVE = "inconclusive"
UNDERPOWERED = "underpowered"


def equivalence_power_floor(margin: float) -> int:
    if margin <= 0:
        return 10**9
    return math.ceil(3.6 / (margin * margin))


@dataclass(frozen=True)
class DeltaCI:
    delta: float
    ci_low: float
    ci_high: float
    p_two_sided: float
    verdict: str
    n_cases: int
    k: int
    n_boot: int
    margin: float


def _phk(bools: Sequence[bool], k: int, draw: list[int] | None) -> float:
    n = len(bools)
    if n == 0:
        return 0.0
    kk = min(k, n)
    sample = [bools[i] for i in draw] if draw is not None else list(bools)
    return pass_hat_k(sum(1 for x in sample if x), len(sample), kk)


def bootstrap_delta_pass_k(
    arm_by_case: Mapping[str, Sequence[bool]],
    control_by_case: Mapping[str, Sequence[bool]],
    *,
    k: int,
    margin: float,
    n_boot: int = 5000,
    alpha: float = 0.05,
    seed: int = 0,
) -> DeltaCI:
    cases = sorted(set(arm_by_case) & set(control_by_case))
    if not cases:
        return DeltaCI(0.0, 0.0, 0.0, 1.0, INCONCLUSIVE, 0, k, n_boot, margin)
    rng = random.Random(seed)  # noqa: S311 — a seeded bootstrap must be reproducible, not secret

    point = sum(
        _phk(arm_by_case[c], k, None) - _phk(control_by_case[c], k, None) for c in cases
    ) / len(cases)

    deltas: list[float] = []
    for _ in range(n_boot):
        picked = [cases[rng.randrange(len(cases))] for _ in range(len(cases))]
        total = 0.0
        for c in picked:
            a, ctrl = arm_by_case[c], control_by_case[c]
            da = [rng.randrange(len(a)) for _ in range(len(a))] if a else []
            dc = [rng.randrange(len(ctrl)) for _ in range(len(ctrl))] if ctrl else []
            total += _phk(a, k, da) - _phk(ctrl, k, dc)
        deltas.append(total / len(picked))
    deltas.sort()

    def _pct(a: float) -> tuple[float, float]:
        return deltas[max(0, int((a / 2) * n_boot))], deltas[
            min(n_boot - 1, int((1 - a / 2) * n_boot))
        ]

    lo, hi = _pct(alpha)
    tost_lo, tost_hi = _pct(2 * alpha)
    le = sum(1 for d in deltas if d <= 0) / n_boot
    ge = sum(1 for d in deltas if d >= 0) / n_boot
    p = min(1.0, 2 * min(le, ge))
    verdict = equivalence_verdict(tost_lo, tost_hi, margin=margin, n_pairs=len(cases))
    return DeltaCI(point, lo, hi, p, verdict, len(cases), k, n_boot, margin)


def equivalence_verdict(ci_low: float, ci_high: float, *, margin: float, n_pairs: int) -> str:
    if ci_low >= margin:
        return SUPERIOR
    if ci_high <= -margin:
        return INFERIOR
    if -margin <= ci_low and ci_high <= margin and ci_low != ci_high:
        return EQUIVALENT if n_pairs >= equivalence_power_floor(margin) else UNDERPOWERED
    return INCONCLUSIVE


def _restricted_mle_phi(b: int, c: int, n: int, delta: float) -> float:
    concordant = n - b - c
    lo = max(1e-12, -delta + 1e-12)
    hi = (1.0 - delta) / 2.0 - 1e-12
    if hi <= lo:
        return max(lo, min(hi, 0.0))

    def score(phi: float) -> float:
        return b / phi + c / (phi + delta) - 2.0 * concordant / (1.0 - 2.0 * phi - delta)

    s_lo, s_hi = score(lo), score(hi)
    if s_lo <= 0.0:
        return lo
    if s_hi >= 0.0:
        return hi
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        s_mid = score(mid)
        if abs(s_mid) < 1e-12 or (hi - lo) < 1e-14:
            return mid
        if s_mid > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _score_z(b: int, c: int, n: int, delta: float) -> float:
    phi = _restricted_mle_phi(b, c, n, delta)
    var = (2.0 * phi + delta - delta * delta) / n
    if var <= 0.0:
        return 0.0
    return ((c - b) / n - delta) / math.sqrt(var)


def _phi_normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


SCORE_TOST_ZERO_DISCORDANT = "zero_discordant"


def equivalence_verdict_score_tost(
    b: int,
    c: int,
    n: int,
    *,
    margin: float,
    alpha: float = 0.05,
) -> tuple[str, str]:
    if n <= 0:
        return (INCONCLUSIVE, "n=0")
    if b + c == 0:
        return (INCONCLUSIVE, SCORE_TOST_ZERO_DISCORDANT)

    def _z_crit(p: float) -> float:
        z = 0.0
        for _ in range(50):
            f = _phi_normal_cdf(z) - p
            fp = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
            step = f / max(fp, 1e-300)
            z -= step
            if abs(step) < 1e-12:
                break
        return z

    zc = _z_crit(1.0 - alpha)
    z_upper_side = _score_z(b, c, n, +margin)
    z_lower_side = _score_z(b, c, n, -margin)

    reject_upper_H0 = z_upper_side < -zc
    reject_lower_H0 = z_lower_side > zc

    if reject_upper_H0 and reject_lower_H0:
        if n < equivalence_power_floor(margin):
            return (UNDERPOWERED, "score-tost")
        return (EQUIVALENT, "score-tost")

    if not reject_upper_H0 and z_upper_side > zc:
        return (SUPERIOR, "score-tost")
    if not reject_lower_H0 and z_lower_side < -zc:
        return (INFERIOR, "score-tost")
    return (INCONCLUSIVE, "score-tost")


def benjamini_hochberg(pvalues: Sequence[float], *, alpha: float = 0.05) -> list[bool]:
    m = len(pvalues)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvalues[i])
    kmax = 0
    for rank, idx in enumerate(order, start=1):
        if pvalues[idx] <= alpha * rank / m:
            kmax = rank
    reject = [False] * m
    for rank, idx in enumerate(order, start=1):
        if rank <= kmax:
            reject[idx] = True
    return reject
