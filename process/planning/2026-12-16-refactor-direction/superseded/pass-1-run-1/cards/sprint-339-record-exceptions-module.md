# Sprint 339 — the record package's exceptions module

```yaml
---
id: 339
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4`.

## scope

Create `src/substrate/record/exceptions.py` holding the twelve exception classes only the run record raises, and reduce `src/substrate/exceptions.py` to the classes it keeps plus a lazy re-export of the twelve (PEP 562 module `__getattr__`, typed under `TYPE_CHECKING`). The property to check: for each of the twelve names, `substrate.exceptions.<name> is substrate.record.exceptions.<name> is substrate.<name>`, and each is a subclass of `substrate.exceptions.SubstrateError`.

## prerequisites

- none (the chunk-1 cards 001–228 are built at `fbddbee4`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/exceptions.py` (117 lines)
- `src/substrate/runtime/__init__.py` lines 9–68 (the same lazy construction, deck chunk 1, Settled 7)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/exceptions.py`

### Invariants

- `process/signals/current.json` is not modified.
- `describe_error`, `SubstrateError`, `ReentrantAppendError`, `InputTypeError`, `NonCanonicalValueError`, `EmbeddedRunFailed` and `InnerRootRequired` stay defined in `src/substrate/exceptions.py`, unchanged.
- Every importer of the twelve names from `substrate.exceptions` keeps working.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/record/exceptions.py`

### Files modified

- `src/substrate/exceptions.py`

### Steps

1. Create `src/substrate/record/exceptions.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions the run record raises."""

from __future__ import annotations

from typing import Any

from ..exceptions import SubstrateError


class FrameTooLargeError(SubstrateError):
    pass


class TornFrameError(SubstrateError):
    pass


class CRCMismatchError(SubstrateError):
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


class RecordGapError(SubstrateError):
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


class FsyncError(SubstrateError):
    pass


class BusLockedError(SubstrateError):
    def __init__(self, message: str, advisory: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.advisory = advisory or {}


class UnsupportedPlatformError(SubstrateError):
    pass


class ProducerNotFound(SubstrateError):
    pass


class SequenceOutOfRange(SubstrateError):
    pass
```

2. Replace the whole of `src/substrate/exceptions.py` so that it reads exactly:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions substrate raises, and `describe_error`, which renders one as text."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .record.exceptions import (
        BusLockedError as BusLockedError,
        CRCMismatchError as CRCMismatchError,
        FrameTooLargeError as FrameTooLargeError,
        FsyncError as FsyncError,
        ProducerNotFound as ProducerNotFound,
        RecordGapError as RecordGapError,
        RecordIncompleteError as RecordIncompleteError,
        SegmentDamagedError as SegmentDamagedError,
        SequenceOutOfRange as SequenceOutOfRange,
        TornFrameError as TornFrameError,
        UnsupportedFrameVersion as UnsupportedFrameVersion,
        UnsupportedPlatformError as UnsupportedPlatformError,
    )


def describe_error(exc: BaseException, *, _depth: int = 0) -> str:
    text = str(exc)
    head = f"{type(exc).__name__}: {text}" if text else type(exc).__name__
    cause = exc.__cause__
    if cause is not None and _depth < 2:
        return f"{head}; caused by {describe_error(cause, _depth=_depth + 1)}"
    return head


class SubstrateError(Exception):
    pass


class ReentrantAppendError(SubstrateError):
    pass


class InputTypeError(SubstrateError):
    pass


class NonCanonicalValueError(ValueError):
    def __init__(self, message: str, at_path: str) -> None:
        super().__init__(f"{message} (at {at_path})")
        self.at_path = at_path


class EmbeddedRunFailed(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


class InnerRootRequired(ValueError):
    pass


_RECORD_EXCEPTIONS = frozenset(
    {
        "BusLockedError",
        "CRCMismatchError",
        "FrameTooLargeError",
        "FsyncError",
        "ProducerNotFound",
        "RecordGapError",
        "RecordIncompleteError",
        "SegmentDamagedError",
        "SequenceOutOfRange",
        "TornFrameError",
        "UnsupportedFrameVersion",
        "UnsupportedPlatformError",
    }
)


def __getattr__(name: str) -> Any:
    if name not in _RECORD_EXCEPTIONS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from .record import exceptions as record_exceptions

    value = getattr(record_exceptions, name)
    globals()[name] = value
    return value
```

   This is the old file with lines 23–86 (`FrameTooLargeError` through `UnsupportedPlatformError` and the blank lines after it) and lines 95–102 (`ProducerNotFound`, `SequenceOutOfRange` and the blank lines after them) deleted, line 7 `from typing import Any` widened to `TYPE_CHECKING, Any`, the `TYPE_CHECKING` block added after it, and `_RECORD_EXCEPTIONS` and `__getattr__` added at the end.
3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/record/exceptions.py src/substrate/exceptions.py`.

### Content assertions

- `grep -qxF 'class SegmentDamagedError(CRCMismatchError):' src/substrate/record/exceptions.py` returns 0.
- `sh -c "! grep -qE '^class (FrameTooLargeError|TornFrameError|CRCMismatchError|SegmentDamagedError|RecordIncompleteError|RecordGapError|UnsupportedFrameVersion|FsyncError|BusLockedError|UnsupportedPlatformError|ProducerNotFound|SequenceOutOfRange)\b' src/substrate/exceptions.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as old, substrate.record.exceptions as new; names = ['BusLockedError','CRCMismatchError','FrameTooLargeError','FsyncError','ProducerNotFound','RecordGapError','RecordIncompleteError','SegmentDamagedError','SequenceOutOfRange','TornFrameError','UnsupportedFrameVersion','UnsupportedPlatformError']; assert all(getattr(old, n) is getattr(new, n) is getattr(substrate, n) and issubclass(getattr(new, n), old.SubstrateError) for n in names); assert new.SegmentDamagedError.__mro__[1] is new.CRCMismatchError"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/exceptions.py src/substrate/exceptions.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/exceptions.py src/substrate/exceptions.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/exceptions.py src/substrate/exceptions.py`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_error_hierarchy.py tests/kernel/test_locking.py tests/test_public_api.py tests/record/ -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`record/exceptions.py` defines the twelve classes, `exceptions.py` no longer defines them and serves each by its module `__getattr__`, and every command above returns 0.

## notes

- Inventory instances E1–E12 (deck, "Exception classes").
- Why lazy: `record/exceptions.py` imports `SubstrateError` from `substrate.exceptions`, so an eager `from .record.exceptions import ...` at the top of `substrate/exceptions.py` would run before `SubstrateError` exists and fail. PEP 562 resolves the name on first use, after both modules are whole. The block goes in card 358, once cards 341–357 have moved every importer.
- `from substrate.exceptions import X` calls the module `__getattr__` for a name the module lacks (PEP 562, "from module import name"), so the 23 importers keep working unchanged until their own cards.
- `ReplayError` joins the module in card 340; `InputTypeError` stays in the root module because `src/substrate/runtime/producer_input.py:27` raises it too (deck, Settled R1).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
