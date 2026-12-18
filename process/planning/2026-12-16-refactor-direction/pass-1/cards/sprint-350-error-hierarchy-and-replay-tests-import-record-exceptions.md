# Sprint 350 — the error-hierarchy and replay tests import the record's exceptions

```yaml
---
id: 350
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–349 leave it.

## scope

In `tests/kernel/test_error_hierarchy.py` and `tests/record/test_replay.py`, import the record exceptions, `ReplayError` included, from `substrate.record.exceptions`. The property to check: neither file imports a record exception from `substrate.exceptions` or `ReplayError` from `substrate.record.replay`, and both pass.

## prerequisites

- 339, 340

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_error_hierarchy.py` (30 lines)
- `tests/record/test_replay.py` (170 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- No test is removed or skipped; the loop at `test_error_hierarchy.py:19-30` keeps its nine classes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_error_hierarchy.py`
- `tests/record/test_replay.py`

### Steps

1. In `tests/kernel/test_error_hierarchy.py`, replace lines 6–17.

   Old:

```python
    from substrate.exceptions import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RecordIncompleteError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.topology.exceptions import RegistrationError
    from substrate.record.replay import ReplayError
```

   New:

```python
    from substrate.exceptions import InputTypeError, SubstrateError
    from substrate.record.exceptions import (
        BusLockedError,
        FsyncError,
        ProducerNotFound,
        RecordIncompleteError,
        ReplayError,
        SequenceOutOfRange,
        UnsupportedPlatformError,
    )
    from substrate.topology.exceptions import RegistrationError
```

2. In `tests/record/test_replay.py`, change line 20.

   Old:

```python
from substrate.record.replay import ReplayError
```

   New:

```python
from substrate.record.exceptions import ReplayError
```

### Content assertions

- `grep -qxF '    from substrate.exceptions import InputTypeError, SubstrateError' tests/kernel/test_error_hierarchy.py` returns 0.
- `sh -c "! grep -qF 'substrate.record.replay import ReplayError' tests/kernel/test_error_hierarchy.py tests/record/test_replay.py"` returns 0.
- `grep -qxF 'from substrate.record.exceptions import ReplayError' tests/record/test_replay.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_error_hierarchy.py tests/record/test_replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_error_hierarchy.py tests/record/test_replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_error_hierarchy.py tests/record/test_replay.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both tests import the record exceptions from their home and pass.

## notes

- Inventory instances T1 (`test_error_hierarchy.py:6-17`) and T2 (`test_replay.py:20`). No mypy: test files are outside `[tool.mypy] files`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
