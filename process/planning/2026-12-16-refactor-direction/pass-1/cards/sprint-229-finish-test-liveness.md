# Sprint 229 — finish `tests/kernel/test_liveness.py`

---
id: 229
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_liveness.py` opens with one sentence saying what it tests, with no section mark.

## prerequisites

- none

## context_files

- `tests/kernel/test_liveness.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_liveness.py`

### Invariants

- No line below the module docstring changes; the three `timeout(10)` marks stay.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_liveness.py`

### Edits

Lines 3–13, old:

```python
"""Liveness / termination regression tests (Priority-A safety net).

A self-feeding Trigger — a Producer emitting an event its OWN Trigger subscribes to —
is the kernel's named divergence hazard ("the substrate provides the tools to prevent
it [firing policies, keyed dedup, TerminationPolicy] but does not detect it", kernel §6).
That bug class manifests as a HANG, not a failed assertion, so it must be caught by a
hard timeout. Every test here carries an explicit timeout and asserts the run TERMINATES
with a finite, expected event count when properly bounded.

The suite-wide `timeout = 30` (pyproject) is the backstop; the per-test marks below are
tighter so a regression fails in a couple of seconds, never wedges the machine."""
```

New:

```python
"""Tests that a self-feeding Trigger bounded by Once, a cooldown or PerKey terminates."""
```

### Content assertions

- `grep -qxF '"""Tests that a self-feeding Trigger bounded by Once, a cooldown or PerKey terminates."""' tests/kernel/test_liveness.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_liveness.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The file imports nothing from `substrate._support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
