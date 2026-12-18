# Sprint 231 — finish `tests/kernel/test_on_failure.py`

---
id: 231
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_on_failure.py` opens with one sentence saying what it tests, with no sprint number.

## prerequisites

- none

## context_files

- `tests/kernel/test_on_failure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_on_failure.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_on_failure.py`

### Edits

Line 3, old:

```python
"""`on_failure` (sprint 455): the Decorator over a Producer body that holds the failure path."""
```

New:

```python
"""Tests that `on_failure` turns a raise in a Producer body into the event its `emit` builds."""
```

### Content assertions

- `grep -qxF '"""Tests that `on_failure` turns a raise in a Producer body into the event its `emit` builds."""' tests/kernel/test_on_failure.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_on_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_on_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_on_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_on_failure.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The file imports nothing from `substrate._support`; `substrate.producer.failure` stays at its path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
