# Sprint 005 — `record/exceptions.py` holds the run record's errors

---
id: 005
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/record/exceptions.py` with the five errors of `_support/errors.py` used only within `record/`. `_support/errors.py` re-exports them. The checkable property: each of the five classes is defined once, in `record/exceptions.py`.

## prerequisites

- 004

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors"
- `src/substrate/exceptions.py`
- `src/substrate/_support/errors.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every importer of `substrate._support.errors` keeps working
- `record/__init__.py` holds only a docstring, so `_support.errors` → `record.exceptions` → `exceptions` ends there and closes no cycle

## artifact contract

### Files created

- `src/substrate/record/exceptions.py`

### Files modified

- `src/substrate/_support/errors.py`

### Edits

Create `src/substrate/record/exceptions.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors only the run record raises and catches."""

from __future__ import annotations

from typing import Any

from ..exceptions import CRCMismatchError, SubstrateError


class FrameTooLargeError(SubstrateError):
    pass


class TornFrameError(SubstrateError):
    pass


class SegmentDamagedError(CRCMismatchError):
    def __init__(
        self,
        message: str,
        *,
        frames: list[dict[str, Any]],
        cut: int,
        segment: str,
        line: int | None,
        expected_seq: int | None,
    ) -> None:
        super().__init__(message)
        self.frames = frames
        self.cut = cut
        self.segment = segment
        self.line = line
        self.expected_seq = expected_seq


class RecordIncompleteError(SubstrateError):
    pass


class UnsupportedFrameVersion(SubstrateError):
    def __init__(self, kind: str, version: int, supported: int) -> None:
        self.kind = kind
        self.version = version
        self.supported = supported
        super().__init__(
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )
```

The line numbers below are `src/substrate/_support/errors.py` as card 004 leaves it.

Lines 10–14, old:

```python
from __future__ import annotations

from typing import Any

from ..exceptions import (
```

New:

```python
from __future__ import annotations

from ..exceptions import (
```

Lines 24–25, old:

```python
)
from ..utils import describe_error
```

New:

```python
)
from ..record.exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
)
from ..utils import describe_error
```

Lines 47–90, the end of the file, old:

```python
class FrameTooLargeError(SubstrateError):
    pass


class TornFrameError(SubstrateError):
    pass


class SegmentDamagedError(CRCMismatchError):
    def __init__(
        self,
        message: str,
        *,
        frames: list[dict[str, Any]],
        cut: int,
        segment: str,
        line: int | None,
        expected_seq: int | None,
    ) -> None:
        super().__init__(message)
        self.frames = frames
        self.cut = cut
        self.segment = segment
        self.line = line
        self.expected_seq = expected_seq


class RecordIncompleteError(SubstrateError):
    pass


class UnsupportedFrameVersion(SubstrateError):
    def __init__(self, kind: str, version: int, supported: int) -> None:
        self.kind = kind
        self.version = version
        self.supported = supported
        super().__init__(
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )


class ReentrantAppendError(SubstrateError):
    pass
```

New:

```python
class ReentrantAppendError(SubstrateError):
    pass
```

### Content assertions

- `sh -c 'test "$(grep -c "^class " src/substrate/record/exceptions.py)" = 5'` returns 0
- `sh -c 'test "$(grep -c "^class " src/substrate/_support/errors.py)" = 1'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/exceptions.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/exceptions.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_framing.py tests/record/test_damage_inside_a_record.py tests/record/test_unsupported_frame_version.py tests/record/test_graph.py tests/kernel/test_error_hierarchy.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The five classes live in `record/exceptions.py`, the old path gives the same classes, and the checks return 0.

## notes

Card 006 adds `ReplayError`. `UnsupportedFrameVersion` keeps its name until pass 3; `ruff-form.toml` already exempts this file from `N818`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
