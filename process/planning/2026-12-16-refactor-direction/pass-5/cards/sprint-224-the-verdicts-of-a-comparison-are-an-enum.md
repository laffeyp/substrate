---
id: 224
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 224 — the verdicts of a comparison are an enum

## scope

The five verdicts of `statistics.py` become the enum `Equivalence`. The bootstrap and the score test each name their steps, and the standard library gives the normal quantile. The tests of the module follow, each on one behavior.

## prerequisites

- 221 (the last card before this one)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/statistics.py`
- `research/assay/report.py`
- `research/tests/assay/test_assay_stats.py`
- `research/scripts/power_sim.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- For the same trials, `k`, margin, number of resamples and seed, `bootstrap_delta_pass_k` gives the same numbers, bit for bit: the random numbers are drawn in the same order.
- Each verdict is equal to the string it was, and is written to a report as that string.
- `equivalence_verdict_score_tost` gives the same verdict and the same note.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/statistics.py`
- `research/tests/assay/test_assay_stats.py`
- `research/scripts/power_sim.py`, its import and two uses

### Edits

1. **`research/assay/statistics.py`**, the whole file. New:

```python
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
```

2. **`research/tests/assay/test_assay_stats.py`**, the whole file. New:

```python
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
```

3. **`research/scripts/power_sim.py`**. Old:

```python
from research.assay.statistics import EQUIVALENT, bootstrap_delta_pass_k  # noqa: E402
```

New:

```python
from research.assay.statistics import Equivalence, bootstrap_delta_pass_k  # noqa: E402
```

Old:

```python
                    _rate(scenario, n, t, margin, EQUIVALENT, seed=1000 + n + t)
```

New:

```python
                    _rate(scenario, n, t, margin, Equivalence.EQUIVALENT, seed=1000 + n + t)
```

4. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/assay/statistics.py research/tests/assay/test_assay_stats.py research/scripts/power_sim.py
```

### Content assertions

- A verdict is written to a report as the string it was: `uv run --locked --extra dev --python 3.12 python -c 'import json, msgspec; from research.assay.statistics import Equivalence; assert json.dumps(msgspec.to_builtins({"v": Equivalence.SUPERIOR})) == "{\"v\": \"superior\"}"'`
- `sh -c '! grep -nE "_phi_normal_cdf|_z_crit|reject_.*H0" research/assay/statistics.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay/statistics.py research/tests/assay/test_assay_stats.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" research/tests/assay/test_assay_stats.py research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_control_plane.py tests/test_structure.py` returns 0

## observation contract

The tests run the statistics on trials they give. One holds the bootstrap to the numbers the code gave before this card, for trials of unequal length.

## rules

- 12: `NormalDist.inv_cdf` gives the quantile that a Newton search of ten lines found; `Random.choice` draws what an index drew.
- 14: drawing the resamples, reading the interval and the two-sided p are each one function.
- 16: the five verdicts are an enum.
- 21: each test is named for one behavior, and each row of a table is a case of its own.

## done criteria

The verdicts have one home and a type.

## notes

E5 correction, 2026-12-20: retain the explicit power-floor ordering assertion alongside the three value cases. The replacement also keeps exact equality for the original zero/one pass rates, the eight-case three-trial directional bootstrap setup and its positive lower-bound assertions, and the explicit exclusions for equal arms. These preserve the original test checks rather than relying on implications from other cases.

The module is called `statistics`, as the one of the standard library. An import without a dot finds the library's, because the folder `research/assay/` is never on the path by itself.

Where the old tests are now. `test_bootstrap_delta_is_repeatable_and_directional` is the test of repeatability and the one of the arm that always passes, which is also `test_bootstrap_maximal_difference_survives_degenerate_guard`. `test_exact_mcnemar_discordant_boundary` is two tests. Every other test keeps its assertions under the name of what it shows.

`DeltaCI` keeps its `@dataclass` until the annotations come out, after pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test and one importer, one concept.
