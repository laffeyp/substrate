---
id: 062
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 062 — the two errors of the embedding Producer gain `Error`

## scope

In `producer/exceptions.py`, `EmbeddedRunFailed` becomes `EmbeddedRunFailedError` and `InnerRootRequired` becomes `InnerRootRequiredError`. Each old name stays as an alias of the renamed class. A new test file, `tests/producer/test_exceptions.py`, shows that the old names still catch the errors.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/producer/exceptions.py`
- `src/substrate/utils.py`

## signal contract

### Emits

- none — no event is added; see the second invariant

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.producer.exceptions import EmbeddedRunFailed, InnerRootRequired` keeps working, without a warning.
- `ProducerFailed.error` opens with the name of the class that was raised, so for these two errors its text now opens with `EmbeddedRunFailedError:` or `InnerRootRequiredError:`. The fields and the rest of the text do not change.

## artifact contract

### Files created

- `tests/producer/test_exceptions.py`

### Files modified

- `src/substrate/producer/exceptions.py`

### Edits

**`src/substrate/producer/exceptions.py`**, lines 10–18, the end of the file. Old:

```python
class EmbeddedRunFailed(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


class InnerRootRequired(SubstrateError, ValueError):
    pass
```

New:

```python
class EmbeddedRunFailedError(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


EmbeddedRunFailed = EmbeddedRunFailedError


class InnerRootRequiredError(SubstrateError, ValueError):
    pass


InnerRootRequired = InnerRootRequiredError
```

**`tests/producer/test_exceptions.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the old names of the embedding Producer's two errors still catch them."""

import pytest

from substrate.producer.exceptions import (
    EmbeddedRunFailed,
    EmbeddedRunFailedError,
    InnerRootRequired,
    InnerRootRequiredError,
)


def test_the_old_name_still_catches_a_failed_inner_run():
    with pytest.raises(EmbeddedRunFailed, match="the inner run failed"):
        raise EmbeddedRunFailedError(
            "the inner run failed", inner_run_id="01JINNER", inner_root="/runs/inner"
        )


def test_the_old_name_still_catches_a_missing_inner_root():
    with pytest.raises(InnerRootRequired, match="no inner root"):
        raise InnerRootRequiredError("no inner root")
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --target-version py312 --select N818 src/substrate/producer/exceptions.py`
- `sh -c '! git grep -nE "(EmbeddedRunFailed|InnerRootRequired):" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/exceptions.py tests/producer/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/exceptions.py tests/producer/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/test_structure.py` returns 0

## observation contract

None beyond the tests; `tests/producer/test_composition.py` runs a failing inner run and reads the recorded error.

## rules

- 6: an error class name ends in `Error`.
- 12: the alias is Python's own, as in cards 001 and 002.
- 21: each test raises the new name and catches the old one, as a caller does.

## done criteria

Both classes end in `Error`, and the old names are the same classes.

## notes

The change in the text of `ProducerFailed.error` is by design (C9): the text is `describe_error(exc)`, which writes the class name. The second assertion shows that no committed record, fixture or test holds the old text, so no record is regenerated. `tests/runtime/test_lifecycle_structs.py:175,179` uses the bare word as sample data and needs no change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
