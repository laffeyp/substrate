# Sprint 222 — finish `tests/kernel/test_event_types.py`

---
id: 222
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_event_types.py` opens with one sentence saying what it tests, without the path `src/substrate/types.py`, which does not exist.

## prerequisites

- none

## context_files

- `tests/kernel/test_event_types.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_event_types.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_event_types.py`

### Edits

Line 3, old:

```python
"""Tests for the core envelope types (src/substrate/types.py)."""
```

New:

```python
"""Tests the Event, ProducerRef, BlobRef and Subscription types."""
```

### Content assertions

- `grep -qxF '"""Tests the Event, ProducerRef, BlobRef and Subscription types."""' tests/kernel/test_event_types.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_event_types.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_event_types.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_event_types.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_event_types.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

Line 8 imports from `substrate.event`, a path the form keeps through `event/__init__.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
