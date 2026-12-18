# Sprint 001 — the package's exceptions module

```yaml
---
id: 001
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `2f3fb7fc`.

## scope

Move `src/substrate/_support/errors.py` to `src/substrate/exceptions.py`, the one exceptions module of the `substrate` package, and leave `src/substrate/_support/errors.py` as a module that re-exports the same 16 names. The property to check: every name `substrate._support.errors` exports is the same object as the name in `substrate.exceptions`, and the old file defines no class and no function.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card (`process/WORKING_AGREEMENT.md`, CT-2), then:

- `src/substrate/_support/errors.py` (105 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/_support/errors.py`

### Invariants

- `process/signals/current.json` is not modified.
- No class, function or message text changes; lines 9–105 of the old file are carried byte for byte.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/exceptions.py`

### Files modified

- `src/substrate/_support/errors.py`

### Steps

1. `git mv src/substrate/_support/errors.py src/substrate/exceptions.py`.
2. In `src/substrate/exceptions.py`, replace lines 3–8 (the docstring that begins `"""Typed exceptions raised before/around a run (design spec §6.3).` and ends with a line holding only `"""`) with this one line:

```python
"""The exceptions substrate raises, and `describe_error`, which renders one as text."""
```

   Lines 1–2 (the licence) and everything from the blank line before `from __future__ import annotations` to the end of the file stay as they are. The file is then 100 lines.
3. Create `src/substrate/_support/errors.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.exceptions` at its old path until the last importer has moved."""

from ..exceptions import (
    BusLockedError,
    CRCMismatchError,
    FrameTooLargeError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    RecordIncompleteError,
    ReentrantAppendError,
    SegmentDamagedError,
    SequenceOutOfRange,
    SubstrateError,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedPlatformError,
    describe_error,
)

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
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/exceptions.py src/substrate/_support/errors.py`.

### Content assertions

- `grep -c '^class ' src/substrate/exceptions.py` prints `15`.
- `grep -c '^def describe_error' src/substrate/exceptions.py` prints `1`.
- `sh -c "! grep -qE '^(class|def) ' src/substrate/_support/errors.py"` returns 0.
- `sh -c "! grep -q '§' src/substrate/exceptions.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as n, substrate._support.errors as o; assert len(o.__all__) == 16 and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/exceptions.py src/substrate/_support/errors.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/exceptions.py src/substrate/_support/errors.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/exceptions.py src/substrate/_support/errors.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_error_hierarchy.py tests/kernel/test_errors_name_the_value.py tests/kernel/test_input_check.py tests/record/test_framing.py tests/test_public_api.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`substrate.exceptions` holds `describe_error` and the 15 exception classes, `substrate._support.errors` re-exports the same objects, and every command above returns 0.

## notes

- Inventory instances N2 and D5. The record-only classes stay in this module; chunk 2 decides what `record/` keeps in an exceptions module of its own.
- 11 chunk-1 files and 34 files outside the chunk still import `substrate._support.errors` (inventory, "Importers"); they keep working through the re-export and move in later cards. `lint-imports` keeps passing because `substrate._support.errors` still exists and `substrate.exceptions` imports nothing.
- `git mv` keeps the file's history on `exceptions.py`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
