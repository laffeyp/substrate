# Sprint 366 — one-sentence docstrings for the `assay` and `coding_problems` packages

```yaml
---
id: 366
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/assay/__init__.py` and `research/assay/coding_problems/__init__.py` with one plain sentence each. Both files keep their imports and code, so neither is empty. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/assay/__init__.py`
- `research/assay/coding_problems/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/__init__.py`
- `research/assay/coding_problems/__init__.py`

### Change 1: `research/assay/__init__.py`, lines 3–14

Old:

```python
"""The objective-validation ("assay") layer — benchmark a topology's OUTCOME against an external
benchmark, distinct from the runtime's intrinsic validation (conformance / replay / observation,
which prove the wiring runs, not that a topology beats a baseline).

Working name "assay" (a test of worth); the package name is provisional pending the vocabulary
session (docs/benchmarking/benchmarking-design-round1.md §8.4). Sprint 2 ships the Oracle taxonomy;
later sprints add the control-ran conformance check and the control plane (Suite / Arm / Trial /
Report).

Layering: research imports `substrate` and `substrate.models` by public name and the `research`
modules beside it; nothing in the `substrate` package imports research.
"""
```

New:

```python
"""The assay package: suites of cases and arms, the oracles that grade them, and the report."""
```

### Change 2: `research/assay/coding_problems/__init__.py`, lines 3–11

Old:

```python
"""A curated, PRE-REGISTERED bank of firewalled coding problems — breadth for the coding claims.

Each problem carries DEV tests (the agent's gate) and HELD-OUT tests (the oracle's grade) on
DISJOINT inputs, so a candidate overfit to the dev inputs fails the held-out grade (the firewall).
The set spans string ops, parsing, search, and small algorithms — enough breadth that "orchestration
reaches the strong model" is a claim about coding, not about one lucky task. The bank is committed
(git-timestamped = the pre-registration); `tests/test_coding_problems.py` verifies every problem is
solvable and the firewall is fair by running a reference solution through both gates.
"""
```

New:

```python
"""The bank of coding problems the assay grades, with dev and held-out tests per problem."""
```

### Content assertions

- `grep -Fxq '"""The assay package: suites of cases and arms, the oracles that grade them, and the report."""' research/assay/__init__.py`
- `grep -Fxq '"""The bank of coding problems the assay grades, with dev and held-out tests per problem."""' research/assay/coding_problems/__init__.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/__init__.py research/assay/coding_problems/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/__init__.py research/assay/coding_problems/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/assay/__init__.py research/assay/coding_problems/__init__.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_coding_problems.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text cites a sprint, a section mark and `tests/test_coding_problems.py`, a path that does not exist. `test_coding_problems.py` runs ruff, mypy and pytest afresh for each problem and takes most of the 11 minutes the research tests took on 2026-12-17; run it in the background or with a long limit.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
