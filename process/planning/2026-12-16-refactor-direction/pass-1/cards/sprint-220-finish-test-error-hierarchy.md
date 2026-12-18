# Sprint 220 — finish `tests/kernel/test_error_hierarchy.py`

---
id: 220
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_error_hierarchy.py` imports its ten errors from the errors modules that define them, and opens with one sentence saying what it tests.

## prerequisites

- 004 (creates `src/substrate/exceptions.py`)
- 005 (defines `RecordIncompleteError` in `src/substrate/record/exceptions.py`)
- 006 (defines `ReplayError` there)
- 031 (defines `RegistrationError` in `src/substrate/exceptions.py`)

## context_files

- `tests/kernel/test_error_hierarchy.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_error_hierarchy.py`

### Invariants

- The nine classes the test checks stay the same, in the same order.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_error_hierarchy.py`

### Edits

Lines 1–17, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    from substrate._support.errors import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RecordIncompleteError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.topology.registration import RegistrationError
    from substrate.record.replay import ReplayError
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that nine public substrate errors are subclasses of `SubstrateError`."""


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    from substrate.exceptions import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RegistrationError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.record.exceptions import RecordIncompleteError, ReplayError
```

### Content assertions

- `grep -qxF '"""Tests that nine public substrate errors are subclasses of `SubstrateError`."""' tests/kernel/test_error_hierarchy.py` returns 0
- `grep -qxF '    from substrate.record.exceptions import RecordIncompleteError, ReplayError' tests/kernel/test_error_hierarchy.py` returns 0
- `sh -c '! grep -qE "topology.registration|record.replay" tests/kernel/test_error_hierarchy.py'` returns 0
- `sh -c '! grep -q "_support" tests/kernel/test_error_hierarchy.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_error_hierarchy.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_error_hierarchy.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_error_hierarchy.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_error_hierarchy.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `_support` module, opens with its sentence, and its test passes.

## notes

The imports stay inside the test: `ruff-form.toml` does not apply `PLC0415` to `tests/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
