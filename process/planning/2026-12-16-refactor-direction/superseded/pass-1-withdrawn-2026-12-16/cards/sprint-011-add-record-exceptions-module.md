# Sprint 011 — `src/substrate/record/exceptions.py` takes the twelve run-record errors

```yaml
---
id: 011
status: pending
phase: 1
pass_kind: architecture
kind: move
---
```

## scope

Create `src/substrate/record/exceptions.py`, the one exceptions module of the `record` package, and move into it the twelve classes still defined in `src/substrate/_support/errors.py`: `FrameTooLargeError`, `TornFrameError`, `CRCMismatchError`, `SegmentDamagedError`, `RecordIncompleteError`, `RecordGapError`, `UnsupportedFrameVersion`, `FsyncError`, `BusLockedError`, `UnsupportedPlatformError`, `ProducerNotFound` and `SequenceOutOfRange`. `_support/errors.py` becomes a file that only re-exports. The property to check: `_support/errors.py` defines no class and offers the same sixteen names.

## prerequisites

- 010

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/_support/errors.py` (as sprint 010 left it: 106 lines; the twelve classes are lines 17–86)
- `src/substrate/exceptions.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- The twelve class definitions are copied character for character.
- Every name importable from `substrate._support.errors` before this sprint is importable from it after, and is the same object.

## artifact contract

### Files created

- `src/substrate/record/exceptions.py` with exactly this content: the two licence lines; the line `"""The exceptions raised when a run record is written, read, locked or replayed."""`; a blank line; `from __future__ import annotations`; a blank line; `from typing import Any`; a blank line; `from ..exceptions import SubstrateError`; two blank lines; then lines 17–86 of `_support/errors.py` (from `class FrameTooLargeError(SubstrateError):` through the `pass` of `class SequenceOutOfRange`).

### Files modified

- `src/substrate/_support/errors.py` — replace the whole file with:

  ```python
  # SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
  # Copyright (C) 2026 Peter Laffey
  """Re-exports `substrate.exceptions` and `substrate.record.exceptions` at their old path."""

  from ..exceptions import InputTypeError, ReentrantAppendError, SubstrateError, describe_error
  from ..record.exceptions import (
      BusLockedError,
      CRCMismatchError,
      FrameTooLargeError,
      FsyncError,
      ProducerNotFound,
      RecordGapError,
      RecordIncompleteError,
      SegmentDamagedError,
      SequenceOutOfRange,
      TornFrameError,
      UnsupportedFrameVersion,
      UnsupportedPlatformError,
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

### Content assertions

- `grep -c "^class " src/substrate/record/exceptions.py` prints `12`.
- `grep -c "^class \|^def " src/substrate/_support/errors.py` prints `0`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate._support.errors as o, substrate.record.exceptions as n; assert o.CRCMismatchError is n.CRCMismatchError and issubclass(n.SegmentDamagedError, n.CRCMismatchError) and len(o.__all__) == 16"` returns 0.

### Command exit codes

Each command is run as `uv run --locked --extra dev --python 3.12 <command>`.

- `python -m pytest tests/kernel/test_error_hierarchy.py tests/record/test_framing.py tests/test_public_api.py -q` returns 0
- `ruff check .` returns 0
- `ruff format --check .` returns 0
- `mypy` returns 0
- `lint-imports` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

The twelve run-record errors are defined in `record/exceptions.py`; `_support/errors.py` is a re-export of sixteen names and nothing else.

## notes

`_support/errors.py` is removed by a later sprint, once no file imports it.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files changed, one concept.
