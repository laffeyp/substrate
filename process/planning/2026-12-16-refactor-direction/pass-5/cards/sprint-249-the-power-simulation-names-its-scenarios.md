---
id: 249
status: pending
phase: 5
pass_kind: functional
---

# Sprint 249 — the power simulation names its scenarios

## scope

`power_sim.py` chooses how good the arm is by a chain of tests on a string. Each scenario becomes a function, and the table that was printed in two places is printed by one.

## prerequisites

- 224 (changes the script's import and a use)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/power_sim.py`, as card 224 leaves it
- `research/assay/statistics.py`, as card 224 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The random numbers are drawn in the same order from the same seeds, so every rate is the same.
- The tables are printed the same, letter for letter.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/power_sim.py`

### Edits

1. **`research/scripts/power_sim.py`**. The docstring stays. Everything after it. New:

```python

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
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/power_sim.py
```

### Content assertions

- Three rates are the ones the old script gave for the same seeds:

```
uv run --locked --extra dev --python 3.12 python -c '
from research.assay.statistics import Equivalence
from research.scripts.power_sim import better_than_control, same_as_control, varied_by_problem, verdict_rate
assert verdict_rate(varied_by_problem, 10, 1, 0.25, Equivalence.INCONCLUSIVE, seed=1011) == 146 / 150
assert verdict_rate(same_as_control, 10, 1, 0.25, Equivalence.INCONCLUSIVE, seed=1011) == 136 / 150
assert verdict_rate(better_than_control, 10, 5, 0.10, Equivalence.SUPERIOR, seed=2015) == 11 / 150
'
```

- `sh -c '! grep -nE "sys\.path|E402|scenario ==" research/scripts/power_sim.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts` returns 0

## observation contract

The first content assertion runs three experiments of 150 simulations each, at the sizes that take the least time.

## rules

- 13: the scenarios are interchangeable behaviors, which is Strategy: a function for each, where a chain of tests chose one.
- 14: one function prints a table.
- 17: a scenario's name says what the arm is.

## done criteria

`research/scripts/` breaks no code of the standard, which the second lint command shows for the whole folder.

## notes

The old chain took every string it did not know for the third scenario.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
