# Sprint 374 — one-sentence docstrings for `swebench/solver/localize.py` and `swebench/solver/firewall.py`

```yaml
---
id: 374
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/solver/localize.py` and `research/swebench/solver/firewall.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/solver/localize.py`
- `research/swebench/solver/firewall.py`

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

- `research/swebench/solver/localize.py`
- `research/swebench/solver/firewall.py`

### Change 1: `research/swebench/solver/localize.py`, lines 3–11

Old:

```python
"""LOCALIZE — the swebench solver's localization phase.

v1: LLM-on-repo-skeleton for file-level localization — the embedding arm is a deliberate cut, GATED
on a measured `recall_at_k` (design §5); without recall measured, a low resolve rate can't be
attributed to localization vs repair. Emits SuspectFiles (the model's suspect set from the issue +
repo skeleton) and EditLocations (the targets the Repairer edits). `recall_at_k(suspect, gold)` is
the observable (#24), computed against the gold-patch files (the ground truth we have at eval time,
NOT shown to the solver).
"""
```

New:

```python
"""The localization Producer that asks a model for suspect files, and recall measures over them."""
```

### Change 2: `research/swebench/solver/firewall.py`, lines 3–10

Old:

```python
"""The solver's input rule: the held-out tests never reach the solver.

`firewall_check` decides, from the instance's own data, whether a SWE-bench instance can be solved
without the solver seeing the tests that grade it; `FirewallViolation` is the typed refusal. Both
lived in `research.swebench.harness` until the solver topology
imported them from assay while assay imported the solver, a package cycle. The rule belongs to
the solver's inputs; assay imports it from here.
"""
```

New:

```python
"""Checks that a SWE-bench instance can be solved without the solver seeing its held-out tests."""
```

### Content assertions

- `grep -Fxq '"""The localization Producer that asks a model for suspect files, and recall measures over them."""' research/swebench/solver/localize.py`
- `grep -Fxq '"""Checks that a SWE-bench instance can be solved without the solver seeing its held-out tests."""' research/swebench/solver/firewall.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/localize.py research/swebench/solver/firewall.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/localize.py research/swebench/solver/firewall.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/solver/localize.py research/swebench/solver/firewall.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_firewall_parser.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text of `localize.py` cites a section mark and a review number; that of `firewall.py` tells where its names used to live.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
