---
id: 083
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 083 — exception tests drop old aliases

## scope

`tests/test_exceptions.py` imports and tests only the `Error`-suffixed public names; the parametrized test that asserts old aliases catch the renamed errors is removed.

## prerequisites

- Pass 6 src cards that remove `ProducerNotFound` and `SequenceOutOfRange` without `Error` from `substrate.exceptions` (deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `tests/test_exceptions.py`
- `src/substrate/exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The hierarchy test still covers every current public error class imported from the module.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_exceptions.py`

### Edits

**`tests/test_exceptions.py`**, imports. Old:

```python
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
```

New:

```python
from substrate.exceptions import (
    BusLockedError,
    FsyncError,
    InputTypeError,
    ProducerNotFoundError,
    RegistrationError,
    SequenceOutOfRangeError,
    SubstrateError,
    UnsupportedPlatformError,
)
```

**`tests/test_exceptions.py`**, remove the entire `@pytest.mark.parametrize` block `test_an_old_name_still_catches_the_renamed_error` and its imports if `pytest` becomes unused except elsewhere—keep `pytest` if still used.

### Content assertions

- `sh -c '! git grep -n ProducerNotFound[^E] tests/test_exceptions.py'`
- `sh -c '! git grep -n SequenceOutOfRange[^E] tests/test_exceptions.py'`
- `sh -c '! git grep -n test_an_old_name_still_catches tests/test_exceptions.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_exceptions.py -q` returns 0

## observation contract

None.

## rules

- 6: tests use names ending in `Error`.
- 21: tests public exception types through imports a caller would use.

## done criteria

The test module no longer names the pass-6 removed alias classes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Artifact contract is gradable.
- [x] One file, one concept.