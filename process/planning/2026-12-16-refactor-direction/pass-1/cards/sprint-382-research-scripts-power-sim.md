# Sprint 382 — a plain docstring, with usage, for `scripts/power_sim.py`

```yaml
---
id: 382
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstring of `research/scripts/power_sim.py` with one plain sentence, followed by the script's usage. Nothing else in the file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rule 8
- `research/scripts/power_sim.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes; every import, name and statement stays.
- The script is not run.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/power_sim.py`

### Change 1: `research/scripts/power_sim.py`, lines 3–19

Old:

```python
"""Power simulation for the equivalence verdict — checkable, not asserted.

Question (the builder's plan): does "10 problems + trials>1" let `full` EARN `equivalent`? Run
synthetic experiments through the REAL stats (`bootstrap_delta_pass_k` + the TOST verdict), sweeping
problems n, trials, and the equivalence margin, under a true-null topology (arm == control on
average), and report P(equivalent). Also a true-difference scenario, to show superiority is earned
at smaller n than equivalence (equivalence is the harder claim).

Two null shapes, because the answer DEPENDS on the variance decomposition:
  - heterogeneous null: per-problem true effect varies (the structure helps on some problems, hurts
    on others, mean ~0) — the realistic "full ~ strong overall, problem-by-problem they differ".
    Here the between-problem variance is irreducible by trials; only n shrinks the CI.
  - homogeneous null: identical per-problem difficulty; the arm/control difference is PURE sampling
    noise — here trials DO shrink the CI. (Unrealistic for real topologies, included for contrast.)

    uv run python research/scripts/power_sim.py
"""
```

New:

```python
"""Simulates how often the assay statistics earn a verdict, by problems, trials and margin.

Usage:
    uv run python research/scripts/power_sim.py

It takes no arguments, reads no environment variable and calls no model. It prints how often
`equivalent` is earned when arm and control are equal on average, once with an effect that
varies by problem and once with none, and how often `superior` is earned when the arm is better
by up to 0.15.
"""
```

### Content assertions

- `grep -Fxq '"""Simulates how often the assay statistics earn a verdict, by problems, trials and margin.' research/scripts/power_sim.py`
- `grep -Fxq 'Usage:' research/scripts/power_sim.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/power_sim.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/power_sim.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/power_sim.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/power_sim.py`

## observation contract

Not required: no behavior changes.

## done criteria

The file opens with the sentence and usage above, and every command returns 0.

## notes

The old text holds history in plain words: "Question (the builder's plan)". No test imports the script, so `py_compile` stands in for one. The three scenarios are `het_null`, `hom_null` and `diff` in `_experiment` and `main`; in `diff` the arm's pass rate is the control's plus 0.15, capped at 1.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
