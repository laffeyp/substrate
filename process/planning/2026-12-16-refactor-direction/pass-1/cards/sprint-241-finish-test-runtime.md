# Sprint 241 — finish `tests/kernel/test_runtime.py`

---
id: 241
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_runtime.py` opens with one sentence saying what it tests, with no section mark.

## prerequisites

- none

## context_files

- `tests/kernel/test_runtime.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_runtime.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_runtime.py`

### Edits

Lines 3–6, old:

```python
"""End-to-end runtime tests against the design-spec event-sequence oracle (§3.2, §3.3).

These are the anti-drift proof: a topology runs, and the persisted record's event
sequence is asserted exactly (single-producer) or by event/count (concurrent)."""
```

New:

```python
"""Tests the events a run records for one Producer, a Trigger and an invalid emission."""
```

### Content assertions

- `grep -qxF '"""Tests the events a run records for one Producer, a Trigger and an invalid emission."""' tests/kernel/test_runtime.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime.py` returns 0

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
