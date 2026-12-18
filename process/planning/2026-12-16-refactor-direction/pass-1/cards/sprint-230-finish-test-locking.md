# Sprint 230 — finish `tests/kernel/test_locking.py`

---
id: 230
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_locking.py` imports `BusLockedError` from `substrate.exceptions` and opens with one sentence saying what it tests.

## prerequisites

- 004 (defines `BusLockedError` in `src/substrate/exceptions.py`)

## context_files

- `tests/kernel/test_locking.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_locking.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_locking.py`

### Edits

Lines 3–8, old:

```python
"""Persistent-bus locking (technical §11) — conformance check 10 in miniature."""

import pytest

from substrate._support.errors import BusLockedError
from substrate.record.locking import acquire_lock, release_lock
```

New:

```python
"""Tests that a locked run-record root refuses a second lock until the first is released."""

import pytest

from substrate.exceptions import BusLockedError
from substrate.record.locking import acquire_lock, release_lock
```

### Content assertions

- `grep -qxF '"""Tests that a locked run-record root refuses a second lock until the first is released."""' tests/kernel/test_locking.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_locking.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_locking.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_locking.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_locking.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_locking.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
