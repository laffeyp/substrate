---
id: 001
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 001 — the two shared errors without `Error` gain it

## scope

In `exceptions.py`, `ProducerNotFound` becomes `ProducerNotFoundError` and `SequenceOutOfRange` becomes `SequenceOutOfRangeError`. Each old name stays as an alias of the renamed class, so code that catches the old name catches the same error. `tests/test_exceptions.py` covers both names.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/exceptions.py`
- `tests/test_exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.exceptions import ProducerNotFound, SequenceOutOfRange` keeps working, without a warning.
- The messages of the errors do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py`
- `tests/test_exceptions.py`

### Edits

**`src/substrate/exceptions.py`**, lines 38–43. Old:

```python
class ProducerNotFound(SubstrateError):
    pass


class SequenceOutOfRange(SubstrateError):
    pass
```

New:

```python
class ProducerNotFoundError(SubstrateError):
    pass


ProducerNotFound = ProducerNotFoundError


class SequenceOutOfRangeError(SubstrateError):
    pass


SequenceOutOfRange = SequenceOutOfRangeError
```

**`tests/test_exceptions.py`**, lines 3–30, the rest of the file. Old:

```python
"""Tests that nine public substrate errors are subclasses of `SubstrateError`."""


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    from substrate.exceptions import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RegistrationError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.record.exceptions import RecordIncompleteError, ReplayError

    for cls in (
        BusLockedError,
        RegistrationError,
        UnsupportedPlatformError,
        FsyncError,
        ProducerNotFound,
        SequenceOutOfRange,
        InputTypeError,
        ReplayError,
        RecordIncompleteError,
    ):
        assert issubclass(cls, SubstrateError), f"{cls.__name__} not under SubstrateError"
```

New:

```python
"""Tests the base class of nine public errors, and the old names of two that were renamed."""

import pytest

from substrate.exceptions import (
    BusLockedError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    ProducerNotFoundError,
    RegistrationError,
    SequenceOutOfRange,
    SequenceOutOfRangeError,
    SubstrateError,
    UnsupportedPlatformError,
)
from substrate.record.exceptions import RecordIncompleteError, ReplayError


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    for cls in (
        BusLockedError,
        RegistrationError,
        UnsupportedPlatformError,
        FsyncError,
        ProducerNotFoundError,
        SequenceOutOfRangeError,
        InputTypeError,
        ReplayError,
        RecordIncompleteError,
    ):
        assert issubclass(cls, SubstrateError), f"{cls.__name__} not under SubstrateError"


@pytest.mark.parametrize(
    ("old", "renamed"),
    [
        (ProducerNotFound, ProducerNotFoundError),
        (SequenceOutOfRange, SequenceOutOfRangeError),
    ],
)
def test_an_old_name_still_catches_the_renamed_error(old, renamed):
    with pytest.raises(old, match="not in the record"):
        raise renamed("not in the record")
```

### Content assertions

- `grep -q "^class ProducerNotFoundError(SubstrateError):$" src/substrate/exceptions.py`
- `grep -q "^class SequenceOutOfRangeError(SubstrateError):$" src/substrate/exceptions.py`
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --target-version py312 --select N818 src/substrate/exceptions.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/exceptions.py tests/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/exceptions.py tests/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_exceptions.py tests/test_structure.py tests/record/test_inspect.py tests/record/test_record_read_model.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: an error class name ends in `Error`.
- 12: the alias is Python's own; no helper is written for it.
- 21: the new test raises the new name and catches the old one, as a caller does.

## done criteria

Both classes end in `Error`, and the old names are the same classes.

## notes

A class renamed by parallel change keeps its old name as a plain alias, as CPython does for `socket.timeout` ("A deprecated alias of `TimeoutError`"). The old name is marked deprecated in `docs/api.md` (card 015) and goes in pass 6. The existing test keeps its name and its nine classes; only its imports move to the top of the file. Card 016 takes the file's `N818` ignore out of `pyproject.toml`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
