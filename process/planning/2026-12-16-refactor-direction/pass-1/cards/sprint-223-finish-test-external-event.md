# Sprint 223 — finish `tests/kernel/test_external_event.py`

---
id: 223
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_external_event.py` imports `RegistrationError` from `substrate.exceptions` and opens with one whole sentence saying what it tests, without the item number B10.

## prerequisites

- The `core` card that creates `src/substrate/exceptions.py` with `RegistrationError` in it.

## context_files

- `tests/kernel/test_external_event.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_external_event.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_external_event.py`

### Edits

Lines 3–9, old:

```python
"""`ExternalEvent` (B10): one check for the three doors an application event enters by, and one
frame on disk whichever door it used.

The doors are `Runtime.resume`, `Runtime.inject_event` and `append_at_rest`. A frame carries a
sequence number, a timestamp and a checksum that differ per record; with those three removed the
frame the event wrote must be the same bytes.
"""
```

New:

```python
"""Tests that an external event is checked and recorded the same way from each of three entries."""
```

Line 27, old:

```python
from substrate.topology.definition import Initial, RegistrationError, Topology
```

New:

```python
from substrate.exceptions import RegistrationError
from substrate.topology.definition import Initial, Topology
```

### Content assertions

- `grep -qxF 'from substrate.exceptions import RegistrationError' tests/kernel/test_external_event.py` returns 0
- `grep -qxF '"""Tests that an external event is checked and recorded the same way from each of three entries."""' tests/kernel/test_external_event.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_external_event.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file imports `RegistrationError` from its home, opens with its sentence and its tests pass.

## notes

The three entries are `Runtime.resume`, `Runtime.inject_event` and `append_at_rest`; the tests name them.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
