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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.assay.statistics import Equivalence, bootstrap_delta_pass_k  # noqa: E402

N_SIM = 150
N_BOOT = 300


def _experiment(scenario: str, n: int, trials: int, margin: float, rng: random.Random) -> str:
    arm: dict[str, list[bool]] = {}
    control: dict[str, list[bool]] = {}
    for i in range(n):
        c = rng.uniform(0.1, 0.9)
        if scenario == "het_null":
            a = min(1.0, max(0.0, c + rng.gauss(0.0, 0.2)))
        elif scenario == "hom_null":
            a = c
        else:
            a = min(1.0, c + 0.15)
        cid = f"p{i}"
        control[cid] = [rng.random() < c for _ in range(trials)]
        arm[cid] = [rng.random() < a for _ in range(trials)]
    dci = bootstrap_delta_pass_k(
        arm, control, k=1, margin=margin, n_boot=N_BOOT, seed=rng.randint(0, 1 << 30)
    )
    return dci.verdict


def _rate(scenario: str, n: int, trials: int, margin: float, verdict: str, seed: int) -> float:
    rng = random.Random(seed)
    hits = sum(1 for _ in range(N_SIM) if _experiment(scenario, n, trials, margin, rng) == verdict)
    return hits / N_SIM


def main() -> None:
    ns = [10, 20, 40, 80]
    trials_grid = [1, 5, 20]
    print(f"P(earn 'equivalent') under a TRUE NULL, by problems n x trials  (N_sim={N_SIM})\n")
    for scenario in ("het_null", "hom_null"):
        for margin in (0.25, 0.10):
            label = "heterogeneous" if scenario == "het_null" else "homogeneous"
            print(f"--- {label} null, margin=±{margin:.2f} ---")
            print("   n  | " + "  ".join(f"trials={t:<2d}" for t in trials_grid))
            for n in ns:
                cells = [
                    _rate(scenario, n, t, margin, Equivalence.EQUIVALENT, seed=1000 + n + t)
                    for t in trials_grid
                ]
                print(f"  {n:3d} | " + "  ".join(f"   {c:4.2f}  " for c in cells))
            print()

    print(
        "For contrast — P(earn 'superior') under a TRUE +0.15 effect, margin=±0.10 (equivalence's mirror):"
    )
    print("   n  | " + "  ".join(f"trials={t:<2d}" for t in trials_grid))
    for n in ns:
        cells = [_rate("diff", n, t, 0.10, "superior", seed=2000 + n + t) for t in trials_grid]
        print(f"  {n:3d} | " + "  ".join(f"   {c:4.2f}  " for c in cells))


if __name__ == "__main__":
    main()
