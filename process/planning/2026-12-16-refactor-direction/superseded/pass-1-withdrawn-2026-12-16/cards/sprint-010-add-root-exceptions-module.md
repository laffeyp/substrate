# Sprint 010 — `src/substrate/exceptions.py` takes `SubstrateError`, `ReentrantAppendError`, `InputTypeError` and `describe_error`

```yaml
---
id: 010
status: pending
phase: 1
pass_kind: architecture
kind: move
---
```

## scope

Create `src/substrate/exceptions.py`, the one exceptions module of the package root, and move into it the four names of `src/substrate/_support/errors.py` that serve the parts at the root: `describe_error`, `SubstrateError`, `ReentrantAppendError` and `InputTypeError`. `_support/errors.py` imports them back and lists every name it offers in `__all__`, so every existing importer keeps working. The property to check: `substrate.exceptions.SubstrateError is substrate._support.errors.SubstrateError`.

## prerequisites

- 009

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/_support/errors.py` (105 lines after sprint 009)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/_support/errors.py`

### Invariants

- The four moved definitions are copied character for character.
- Every name importable from `substrate._support.errors` before this sprint is importable from it after, and is the same object.

## artifact contract

### Files created

- `src/substrate/exceptions.py` with exactly this content: the two licence lines (lines 1–2 of `_support/errors.py`); the line `"""The exceptions the parts at the package root raise, and `describe_error`."""`; a blank line; `from __future__ import annotations`; two blank lines; lines 15–25 of `_support/errors.py` (`describe_error` and `class SubstrateError`); two blank lines; lines 92–97 of `_support/errors.py` (`class ReentrantAppendError` and `class InputTypeError`).

### Files modified

- `src/substrate/_support/errors.py`:
  - delete lines 92–97 (`class ReentrantAppendError` … `class InputTypeError` with its `pass`) and the two blank lines before `class ProducerNotFound` that become surplus, so two blank lines separate `class UnsupportedPlatformError` from `class ProducerNotFound`;
  - delete lines 15–25 (`def describe_error` … `class SubstrateError` with its `pass`) and put in their place the one line `from ..exceptions import InputTypeError, ReentrantAppendError, SubstrateError, describe_error`, with one blank line above it (after `from typing import Any`) and two blank lines below it;
  - append at the end of the file, after two blank lines:

    ```python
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

- `grep -c "^class \|^def " src/substrate/exceptions.py` prints `4`.
- `grep -c "^class " src/substrate/_support/errors.py` prints `12`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as n, substrate._support.errors as o; assert all(getattr(n, x) is getattr(o, x) for x in ('SubstrateError', 'ReentrantAppendError', 'InputTypeError', 'describe_error'))"` returns 0.

### Command exit codes

Each command is run as `uv run --locked --extra dev --python 3.12 <command>`.

- `python -m pytest tests/kernel/test_error_hierarchy.py tests/test_public_api.py -q` returns 0
- `ruff check .` returns 0
- `ruff format --check .` returns 0
- `mypy` returns 0
- `lint-imports` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

`substrate.exceptions` exists with the four names, and `_support/errors.py` offers the same sixteen names as before.

## notes

The name `exceptions.py` follows `asyncio.exceptions`, `click.exceptions` and `requests.exceptions`. The twelve classes left in `_support/errors.py` move to `src/substrate/record/exceptions.py` in sprint 011.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files changed, one concept.
