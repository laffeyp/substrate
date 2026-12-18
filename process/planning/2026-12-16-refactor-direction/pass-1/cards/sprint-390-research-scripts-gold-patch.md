# Sprint 390 — plain docstrings, with usage, for `scripts/assay_workspace_gate.py` and `scripts/flask_solve.py`

```yaml
---
id: 390
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/scripts/assay_workspace_gate.py` and `research/scripts/flask_solve.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/assay_workspace_gate.py`
- `research/scripts/flask_solve.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.
- Neither script is run: both start containers.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_workspace_gate.py`
- `research/scripts/flask_solve.py`

### Change 1: `research/scripts/assay_workspace_gate.py`, lines 3–10

Old:

```python
"""Step-1 anti-fake gate: the GOLD patch, round-tripped through the NEW workspace seam, must grade
resolved.

Clone flask-4045 at base_commit (host_clone) -> git apply the gold source fix -> workspace_diff (the
seam both backends use) -> grade with the official harness. Confirms the general seam produces a
gradeable patch (gold -> resolved). The empty -> not-resolved half is structural (grade_patch
returns False on an empty patch without invoking Docker). Env-gated (git + Docker), slow.
"""
```

New:

```python
"""Checks that the gold flask-4045 patch, taken through the workspace diff, grades as resolved.

Usage:
    uv run python research/scripts/assay_workspace_gate.py

It takes no arguments and needs the `swebench` extra, git and Docker. It exits 0 when the patch
resolves, 2 when the gold patch does not apply, and 3 when the patch does not resolve.
"""
```

### Change 2: `research/scripts/flask_solve.py`, lines 3–10

Old:

```python
"""First real solve, gold-fed (controlled): take flask-4045's known fix, reshape it into the
find/replace edits the solver speaks, apply it through our applier on a real flask checkout, and
confirm it round-trips.

Stage 1 (this file, run directly): the diff->SEARCH/REPLACE conversion + a real flask checkout +
apply, proving the known fix survives the trip through our applier. Stage 2 (the full pipeline +
oracle grade) builds on a verified stage 1.
"""
```

New:

```python
"""Solves pallets__flask-4045 from its known fix through the applier and the solver pipeline.

Usage:
    uv run python research/scripts/flask_solve.py

It takes no arguments, calls no model, and needs the `swebench` extra, git and Docker. It exits 2
when the fix does not survive the applier and 3 when the pipeline selects no patch.
"""
```

### Content assertions

- `grep -Fxq '"""Checks that the gold flask-4045 patch, taken through the workspace diff, grades as resolved.' research/scripts/assay_workspace_gate.py`
- `grep -Fxq '"""Solves pallets__flask-4045 from its known fix through the applier and the solver pipeline.' research/scripts/flask_solve.py`
- `grep -Fxq 'Usage:' research/scripts/assay_workspace_gate.py`
- `grep -Fxq 'Usage:' research/scripts/flask_solve.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_workspace_gate.py research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_workspace_gate.py research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/assay_workspace_gate.py research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_workspace_gate.py research/scripts/flask_solve.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

No test imports either script, and both import `datasets`, which is not installed, so `py_compile` stands in for a test. The old text of `flask_solve.py` cites stages and calls the pipeline a later step, though `main` runs it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
