# Sprint 383 — one-sentence docstrings for `swebench/matrix.py` and `swebench/host.py`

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

Replace the module docstrings of `research/swebench/matrix.py` and `research/swebench/host.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/matrix.py`
- `research/swebench/host.py`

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

- `research/swebench/matrix.py`
- `research/swebench/host.py`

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

### Change 2: `research/swebench/host.py`, lines 3–14

Old:

```python
"""Host backend — run a coding step on the host so its edits land in a clone, then `workspace_diff`.

The first, non-executing arm, deliberately minimal: a model picks the file to change from the repo
skeleton, reads it, and emits SEARCH/REPLACE edits; the existing applier writes them into the host
clone; the general `workspace_diff` is the patch; the official harness grades it. Low quality is the
honest starting point — the point is that the HOST BRIDGE (clone → a real model edits → diff →
official grader) works end to end.

This is a plain function (not yet a substrate topology) so the first real score is unblocked;
wrapping a coding topology around the same workspace seam (and the container backend for executing
agents) is the next step. The model interface is a `Responder`, so any model/producer drops in.
"""
```

New:

```python
"""Solves a SWE-bench instance in a host clone, where a model picks one file and edits it."""
```

### Content assertions

- `grep -Fxq '"""Builds the host, container and repair arms and the suite that compares them on SWE-bench."""' research/swebench/matrix.py`
- `grep -Fxq '"""Solves a SWE-bench instance in a host clone, where a model picks one file and edits it."""' research/swebench/host.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/matrix.py research/swebench/host.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/matrix.py research/swebench/host.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/matrix.py research/swebench/host.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_assay_swebench_host.py research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text of `matrix.py` runs to three paragraphs and leaves out the repair arm the module also builds. That of `host.py` calls a topology around this step and a container backend "the next step"; both exist, in `host_arm` (`research/swebench/matrix.py` line 128) and in `container.py` and `container_agent.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
