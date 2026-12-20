---
id: 001
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 001 — the error of a record that is not at rest has its home

## scope

`RecordNotAtRestError` is defined in `src/substrate/record/exceptions.py`, beside the other errors of the run record. `src/substrate/runtime/exceptions.py` only re-exports it, so every old path gives the same class.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The core" under "What pass 5 changes"
- `src/substrate/record/exceptions.py`
- `src/substrate/runtime/exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The class keeps its name and its two bases, `SubstrateError` and `RuntimeError`.
- `substrate.RecordNotAtRestError`, `substrate.runtime.RecordNotAtRestError` and `substrate.runtime.external_event.RecordNotAtRestError` are the one class.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/exceptions.py`
- `src/substrate/runtime/exceptions.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`src/substrate/record/exceptions.py`**, lines 39–40. Old:

```python
class RecordIncompleteError(SubstrateError):
    pass
```

New:

```python
class RecordIncompleteError(SubstrateError):
    pass


class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass
```

**`src/substrate/runtime/exceptions.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `RecordNotAtRestError`, kept for the modules that still import it."""

from ..record.exceptions import RecordNotAtRestError

__all__ = ["RecordNotAtRestError"]
```

### Content assertions

- The old paths give the one class:

```
uv run --locked --extra dev --python 3.12 python -c '
import substrate
from substrate.record.exceptions import RecordNotAtRestError as error
from substrate.runtime import RecordNotAtRestError as old
from substrate.runtime.external_event import RecordNotAtRestError as older
assert substrate.RecordNotAtRestError is error is old is older
assert error.__module__ == "substrate.record.exceptions"
assert issubclass(error, substrate.SubstrateError) and issubclass(error, RuntimeError)
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/exceptions.py src/substrate/runtime/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/exceptions.py src/substrate/runtime/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/exceptions.py src/substrate/runtime/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_append_at_rest.py tests/record/test_damage_inside_a_record.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: the error stands in the errors module of the area it belongs to.
- 12: the one class is moved, and no second one is written.

## done criteria

The class is defined once, in `record/`, and the old path re-exports it.

## notes

The form fixes the place. No import goes round: when `substrate` is loaded, `substrate.record` is complete before `substrate.runtime.exceptions` is read. The old path goes in pass 6 with `runtime/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
