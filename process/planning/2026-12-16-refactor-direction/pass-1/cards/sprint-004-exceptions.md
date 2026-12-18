# Sprint 004 — the top `exceptions.py` holds the errors several areas use

---
id: 004
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/exceptions.py` with `SubstrateError` and the eight errors of `_support/errors.py` that more than one area uses. `_support/errors.py` re-exports the nine. The checkable property: each of the nine classes is defined once, in `exceptions.py`.

## prerequisites

- 002

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors"
- `src/substrate/_support/errors.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every importer of `substrate._support.errors` keeps working
- `exceptions.py` imports nothing of `substrate`, so no import cycle passes through it

## artifact contract

### Files created

- `src/substrate/exceptions.py`

### Files modified

- `src/substrate/_support/errors.py`

### Edits

Create `src/substrate/exceptions.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The library's shared errors, under `SubstrateError`; a part's own are in its `exceptions.py`."""

from __future__ import annotations


class SubstrateError(Exception):
    pass


class CRCMismatchError(SubstrateError):
    pass


class RecordGapError(SubstrateError):
    pass


class FsyncError(SubstrateError):
    pass


class BusLockedError(SubstrateError):
    def __init__(self, message: str, advisory: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.advisory = advisory or {}


class UnsupportedPlatformError(SubstrateError):
    pass


class InputTypeError(SubstrateError):
    pass


class ProducerNotFound(SubstrateError):
    pass


class SequenceOutOfRange(SubstrateError):
    pass
```

The line numbers below are `src/substrate/_support/errors.py` as card 002 leaves it.

Line 14, old:

```python
from ..utils import describe_error
```

New:

```python
from ..exceptions import (
    BusLockedError,
    CRCMismatchError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    SequenceOutOfRange,
    SubstrateError,
    UnsupportedPlatformError,
)
from ..utils import describe_error
```

Lines 36–40, old:

```python
class SubstrateError(Exception):
    pass


class FrameTooLargeError(SubstrateError):
```

New:

```python
class FrameTooLargeError(SubstrateError):
```

Lines 48–52, old:

```python
class CRCMismatchError(SubstrateError):
    pass


class SegmentDamagedError(CRCMismatchError):
```

New:

```python
class SegmentDamagedError(CRCMismatchError):
```

Lines 75–79, old:

```python
class RecordGapError(SubstrateError):
    pass


class UnsupportedFrameVersion(SubstrateError):
```

New:

```python
class UnsupportedFrameVersion(SubstrateError):
```

Lines 90–117, the end of the file, old:

```python
class FsyncError(SubstrateError):
    pass


class BusLockedError(SubstrateError):
    def __init__(self, message: str, advisory: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.advisory = advisory or {}


class UnsupportedPlatformError(SubstrateError):
    pass


class ReentrantAppendError(SubstrateError):
    pass


class InputTypeError(SubstrateError):
    pass


class ProducerNotFound(SubstrateError):
    pass


class SequenceOutOfRange(SubstrateError):
    pass
```

New:

```python
class ReentrantAppendError(SubstrateError):
    pass
```

### Content assertions

- `sh -c 'test "$(grep -c "^class " src/substrate/exceptions.py)" = 9'` returns 0
- `sh -c 'test "$(grep -c "^class " src/substrate/_support/errors.py)" = 6'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[exceptions.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_error_hierarchy.py tests/kernel/test_locking.py tests/kernel/test_input_check.py tests/record/test_read_range.py tests/record/test_inspect.py tests/record/test_record_writer.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The nine classes live in `exceptions.py`, the old path gives the same classes, and the checks return 0.

## notes

`ProducerNotFound` and `SequenceOutOfRange` keep their names until pass 3; `ruff-form.toml` already exempts this file from `N818`. Cards 007 and 031 add `NonCanonicalValueError` and `RegistrationError`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
