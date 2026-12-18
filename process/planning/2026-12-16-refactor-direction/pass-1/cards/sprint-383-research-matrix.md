# Sprint 383 — a one-sentence docstring for `swebench/matrix.py`

```yaml
---
id: 383
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstring of `research/swebench/matrix.py` with one plain sentence. Nothing else in the file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/matrix.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/matrix.py`

### Change 1: `research/swebench/matrix.py`, lines 3–16

Old:

```python
"""The SWE-bench matrix — run the backends as Arms over a frozen set and compare them with the real
stats.

Each backend (host / container) becomes a one-producer substrate topology: a producer runs the
backend's solve and emits its patch as a `SelectedPatch`. That makes them genuine Arms, so the
existing assay control plane drives everything unchanged — `run_suite` runs each (Arm × Case ×
Trial), `swebench_record_oracle` grades the SelectedPatch via the official harness, and
`build_report` gives the paired McNemar / two-level bootstrap + the equivalence power floor (n<~90
can't claim equivalence). The first DEFENSIBLE comparison, not n=5 anecdotes.

Token/time note: these arms call the model directly (not the metered Responder path), so no
`ModelUsage` lands on the record yet — the report's token totals are 0 for them; the real wall-clock
(`elapsed_ms`) IS measured (it times the whole solve). Wiring metered calls is a later refinement.
"""
```

New:

```python
"""Builds the host, container and repair arms and the suite that compares them on SWE-bench."""
```

### Content assertions

- `grep -Fxq '"""Builds the host, container and repair arms and the suite that compares them on SWE-bench."""' research/swebench/matrix.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/matrix.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/matrix.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/matrix.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

## observation contract

Not required: no behavior changes.

## done criteria

The file opens with the one sentence above, and every command returns 0.

## notes

The old text runs to three paragraphs and leaves out the repair arm the module also builds.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
