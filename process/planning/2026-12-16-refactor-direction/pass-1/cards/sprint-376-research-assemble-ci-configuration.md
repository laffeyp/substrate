# Sprint 376 — one-sentence docstrings for `swebench/solver/assemble.py` and `swebench/solver/ci_configuration.py`

```yaml
---
id: 376
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/solver/assemble.py` and `research/swebench/solver/ci_configuration.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/solver/assemble.py`
- `research/swebench/solver/ci_configuration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays, so the committed run record `research/swebench/solver/records/ci_mode.record` is unchanged.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/assemble.py`
- `research/swebench/solver/ci_configuration.py`

### Change 1: `research/swebench/solver/assemble.py`, lines 3–13

Old:

```python
"""ASSEMBLE — the swebench_solver topology: LOCALIZE -> best-of-N REPAIR -> emit the first patch
that applied, one event-sourced graph that ends on a RepairSummary.

Composes the shared `best_of_n_fragment` (drafter, validator, judge, seeder and their Triggers) with
the swebench phase factories (localizer, repair drafter/validator) and the post-loop selector and
outcome. LOCALIZE seeds the loop (the seeder fires on EditLocations rather than as an Initial), and
SELECT runs after the loop's Solved.

  localizer(initial) -EditLocations-> seed -> [best-of-N: drafter -> validator(applier) -> judge]
  -Solved-> selector(first applied patch) -SelectedPatch-> outcome -RepairSummary
"""
```

New:

```python
"""The SWE-bench repair topology: localize, draft edits, apply them, and select one that applied."""
```

### Change 2: `research/swebench/solver/ci_configuration.py`, lines 3–14

Old:

```python
"""CI-mode factory for `swebench_repair_topology` — Sprint 188 (roadmap v2 S2 part 2 of 2).

Like `examples/ci_configurations.py`, a zero-arg factory constructs a fully-configured topology
with deterministic responders, so it runs with no network and produces a byte-stable record.
`swebench_repair` requires a git checkout on disk (the SEARCH/REPLACE applier clones the base and
applies edits); the factory below creates a fixture repo at a deterministic path so the recorded run
is stable across regenerations.

The fixture path defaults to `~/.substrate/ci-fixtures/swebench_repair/`. Override with
`SUBSTRATE_CI_FIXTURE_ROOT`. The factory writes the fixture idempotently: first call
initializes the repo, subsequent calls reuse it. `git init` runs once; `git commit` runs once.
"""
```

New:

```python
"""A zero-argument factory for the SWE-bench repair topology on a local fixture repository."""
```

### Content assertions

- `grep -Fxq '"""The SWE-bench repair topology: localize, draft edits, apply them, and select one that applied."""' research/swebench/solver/assemble.py`
- `grep -Fxq '"""A zero-argument factory for the SWE-bench repair topology on a local fixture repository."""' research/swebench/solver/ci_configuration.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/assemble.py research/swebench/solver/ci_configuration.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/assemble.py research/swebench/solver/ci_configuration.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/solver/assemble.py research/swebench/solver/ci_configuration.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_solver.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_declared_384.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text of `ci_configuration.py` cites a sprint and a roadmap part.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
