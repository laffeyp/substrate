# Sprint 034 — `bus/exceptions.py` holds `ReentrantAppendError`

---
id: 034
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/bus/exceptions.py` with `ReentrantAppendError`, moved from `src/substrate/_support/errors.py`, which gives it when it is read and then defines no class. The checkable property: the class is defined once, in `bus/exceptions.py`.

## prerequisites

- 005, 033, 221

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
- `_support/errors.py` does not import `bus.exceptions` while it loads: that would run `bus/__init__.py`, which loads the Bus, which imports `ReentrantAppendError` back from a partly loaded `_support.errors`
- `__getattr__` tests the name before it imports. Python asks a module for `__path__` at every `from … import`, and that question must not load the Bus.

## artifact contract

### Files created

- `src/substrate/bus/exceptions.py`

### Files modified

- `src/substrate/_support/errors.py`

### Edits

Create `src/substrate/bus/exceptions.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error only the Bus raises."""

from __future__ import annotations

from ..exceptions import SubstrateError


class ReentrantAppendError(SubstrateError):
    pass
```

Replace the whole of `src/substrate/_support/errors.py`. As card 005 leaves it, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed exceptions raised before/around a run (design spec §6.3).

Things that happen *during* a run land on the log as events; these are the
small set of conditions the bus itself can't carry (registration, file/lock,
fsync, reentrancy). All carry the same kind of typed fields the log events would.
"""

from __future__ import annotations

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
from ..record.exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
)
from ..utils import describe_error

__all__ = [
    "BusLockedError",
    "CRCMismatchError",
    "FrameTooLargeError",
    "FsyncError",
    "InputTypeError",
    "ProducerNotFound",
    "RecordGapError",
    "RecordIncompleteError",
    "ReentrantAppendError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "SubstrateError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
    "describe_error",
]


class ReentrantAppendError(SubstrateError):
    pass
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the errors from their homes; `ReentrantAppendError` loads when read."""

from __future__ import annotations

from typing import TYPE_CHECKING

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
from ..record.exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
)
from ..utils import describe_error

if TYPE_CHECKING:
    from ..bus.exceptions import ReentrantAppendError

__all__ = [
    "BusLockedError",
    "CRCMismatchError",
    "FrameTooLargeError",
    "FsyncError",
    "InputTypeError",
    "ProducerNotFound",
    "RecordGapError",
    "RecordIncompleteError",
    "ReentrantAppendError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "SubstrateError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
    "describe_error",
]


def __getattr__(name: str) -> type[SubstrateError]:
    if name != "ReentrantAppendError":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from ..bus import exceptions

    return exceptions.ReentrantAppendError
```

### Content assertions

- `grep -q "^class ReentrantAppendError(SubstrateError):" src/substrate/bus/exceptions.py` returns 0
- `sh -c '! grep -q "^class " src/substrate/_support/errors.py'` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "from substrate import ReentrantAppendError; from substrate.bus import exceptions; assert ReentrantAppendError is exceptions.ReentrantAppendError"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/bus/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/bus/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "bus/exceptions.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_error_hierarchy.py tests/kernel/test_runtime.py tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`ReentrantAppendError` lives in `bus/exceptions.py`, the old path gives the same class, and the checks return 0.

## notes

When the Bus asks `_support.errors` for the class, `substrate.bus` is partly loaded; importing its submodule `exceptions` still succeeds, because that submodule imports only the top `exceptions.py`. Card 035 ends that detour.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
