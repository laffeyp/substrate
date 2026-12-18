# Sprint 358 — remove the old places of the record's exceptions

```yaml
---
id: 358
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `fbddbee4` as cards 339–357 leave it.

## scope

Delete the lazy re-export of the twelve record exceptions from `src/substrate/exceptions.py`, and the `ReplayError as ReplayError` re-export from `src/substrate/record/replay.py`, now that nothing imports either name from those places. The property to check: `substrate.exceptions` has no attribute `CRCMismatchError` (or any of the twelve), and `replay.py` imports `ReplayError` in plain form.

## prerequisites

- 341–357

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/exceptions.py` (as card 339 leaves it)
- `src/substrate/record/replay.py` (as cards 340 and 344 leave it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- `substrate.__all__` and every name in it are unchanged.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py`
- `src/substrate/record/replay.py`

### Steps

1. Replace the whole of `src/substrate/exceptions.py` so that it reads exactly:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions substrate raises, and `describe_error`, which renders one as text."""

from __future__ import annotations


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
```

   This is the file card 339 wrote with the `from typing import TYPE_CHECKING, Any` line, the `if TYPE_CHECKING:` block, `_RECORD_EXCEPTIONS` and `__getattr__` deleted; nothing else in it uses `Any`.
2. In `src/substrate/record/replay.py`, replace lines 39–40.

   Old:

```python
from .exceptions import CRCMismatchError, RecordIncompleteError
from .exceptions import ReplayError as ReplayError
```

   New:

```python
from .exceptions import CRCMismatchError, RecordIncompleteError, ReplayError
```

### Content assertions

- `sh -c "! grep -qE 'TYPE_CHECKING|__getattr__|record' src/substrate/exceptions.py"` returns 0.
- `grep -qxF 'from .exceptions import CRCMismatchError, RecordIncompleteError, ReplayError' src/substrate/record/replay.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as x; names = ['BusLockedError','CRCMismatchError','FrameTooLargeError','FsyncError','ProducerNotFound','RecordGapError','RecordIncompleteError','SegmentDamagedError','SequenceOutOfRange','TornFrameError','UnsupportedFrameVersion','UnsupportedPlatformError']; assert not any(hasattr(x, n) for n in names); assert all(n in substrate.__all__ and hasattr(substrate, n) for n in names + ['ReplayError'])"` returns 0.
- `sh -c "! git grep -nE 'from (substrate\.|\.+)exceptions import .*(FrameTooLargeError|TornFrameError|CRCMismatchError|SegmentDamagedError|RecordIncompleteError|RecordGapError|UnsupportedFrameVersion|FsyncError|BusLockedError|UnsupportedPlatformError|ProducerNotFound|SequenceOutOfRange)' -- '*.py' ':(exclude)src/substrate/record'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/exceptions.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/exceptions.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/exceptions.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/ tests/kernel/test_error_hierarchy.py tests/kernel/test_locking.py tests/kernel/test_append_at_rest.py tests/kernel/test_robustness_storage_and_cooldown.py tests/command_line/ tests/test_public_api.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

The twelve record exceptions and `ReplayError` have one place each, `record/exceptions.py`, and every command above returns 0.

## notes

- Closes instances E1–E13 (deck chunk 1, Settled 13: an old place substrate-ui does not import goes inside pass 1). substrate-ui imports neither `substrate.exceptions` nor `ReplayError` from `substrate.record.replay` (`git grep` at substrate-ui `ca6087b5`, deck "Inventory").
- The last assertion excludes `src/substrate/record`, whose modules import from `.exceptions` (their own package) after 341–345; its `\.+` matches the `.exceptions` and `..exceptions` forms and also the `...exceptions` relative form.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
