# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Simulates how often the assay statistics earn a verdict, by problems, trials and margin.

Usage:
    uv run python research/scripts/power_sim.py

It takes no arguments, reads no environment variable and calls no model. It prints how often
`equivalent` is earned when arm and control are equal on average, once with an effect that
varies by problem and once with none, and how often `superior` is earned when the arm is better
by up to 0.15.
"""

from __future__ import annotations

import random
from collections.abc import Callable

from research.assay.statistics import Equivalence, bootstrap_delta_pass_k

N_SIM = 150
N_BOOT = 300
PROBLEM_COUNTS = (10, 20, 40, 80)
TRIAL_COUNTS = (1, 5, 20)

type ArmRate = Callable[[float, random.Random], float]


def main() -> None:
    print(f"P(earn 'equivalent') under a TRUE NULL, by problems n x trials  (N_sim={N_SIM})\n")
    for label, arm_rate in (
        ("heterogeneous", varied_by_problem),
        ("homogeneous", same_as_control),
    ):
        for margin in (0.25, 0.10):
            print(f"--- {label} null, margin=±{margin:.2f} ---")
            _print_table(arm_rate, margin, Equivalence.EQUIVALENT, first_seed=1000)
            print()
    print(
        "For contrast — P(earn 'superior') under a TRUE +0.15 effect, margin=±0.10 "
        "(equivalence's mirror):"
    )
    _print_table(better_than_control, 0.10, Equivalence.SUPERIOR, first_seed=2000)


def varied_by_problem(control_rate: float, rng: random.Random) -> float:
    return min(1.0, max(0.0, control_rate + rng.gauss(0.0, 0.2)))


def same_as_control(control_rate: float, _rng: random.Random) -> float:
    return control_rate


def better_than_control(control_rate: float, _rng: random.Random) -> float:
    return min(1.0, control_rate + 0.15)


def _print_table(
    arm_rate: ArmRate, margin: float, verdict: Equivalence, *, first_seed: int
) -> None:
    print("   n  | " + "  ".join(f"trials={trials:<2d}" for trials in TRIAL_COUNTS))
    for n in PROBLEM_COUNTS:
        rates = [
            verdict_rate(arm_rate, n, trials, margin, verdict, seed=first_seed + n + trials)
            for trials in TRIAL_COUNTS
        ]
        print(f"  {n:3d} | " + "  ".join(f"   {rate:4.2f}  " for rate in rates))


def verdict_rate(
    arm_rate: ArmRate, n: int, trials: int, margin: float, verdict: Equivalence, *, seed: int
) -> float:
    rng = random.Random(seed)
    earned = [_experiment(arm_rate, n, trials, margin, rng) for _ in range(N_SIM)]
    return earned.count(verdict) / N_SIM


def _experiment(
    arm_rate: ArmRate, n: int, trials: int, margin: float, rng: random.Random
) -> Equivalence:
    arm: dict[str, list[bool]] = {}
    control: dict[str, list[bool]] = {}
    for i in range(n):
        control_rate = rng.uniform(0.1, 0.9)
        rate = arm_rate(control_rate, rng)
        control[f"p{i}"] = [rng.random() < control_rate for _ in range(trials)]
        arm[f"p{i}"] = [rng.random() < rate for _ in range(trials)]
    return bootstrap_delta_pass_k(
        arm, control, k=1, margin=margin, n_boot=N_BOOT, seed=rng.randint(0, 1 << 30)
    ).verdict


if __name__ == "__main__":
    main()
