# Sprint 349 — `conformance/record_checks.py` and `runtime/execution.py` import the record's exceptions

```yaml
---
id: 349
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (cross-package: `conformance`). Written against substrate `fbddbee4` as cards 339–348 leave it.

## scope

Change the record-exception imports of `src/substrate/conformance/record_checks.py` and `src/substrate/runtime/execution.py` to `..record.exceptions`; `execution.py` keeps `describe_error` from `..exceptions`. The property to check: neither file imports a record exception from `substrate.exceptions`.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/record_checks.py` (234 lines)
- `src/substrate/runtime/execution.py` (280 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines named below change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/record_checks.py`
- `src/substrate/runtime/execution.py`

### Steps

1. In `src/substrate/conformance/record_checks.py`, change line 15.

   Old:

```python
from ..exceptions import BusLockedError, ProducerNotFound
```

   New:

```python
from ..record.exceptions import BusLockedError, ProducerNotFound
```

2. In `src/substrate/runtime/execution.py`, change line 17.

   Old:

```python
from ..exceptions import FsyncError, describe_error
```

   New (two lines):

```python
from ..exceptions import describe_error
from ..record.exceptions import FsyncError
```

### Content assertions

- `grep -qxF 'from ..record.exceptions import BusLockedError, ProducerNotFound' src/substrate/conformance/record_checks.py` returns 0.
- `grep -qxF 'from ..exceptions import describe_error' src/substrate/runtime/execution.py` returns 0.
- `grep -qxF 'from ..record.exceptions import FsyncError' src/substrate/runtime/execution.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/record_checks.py src/substrate/runtime/execution.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/record_checks.py src/substrate/runtime/execution.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/conformance/record_checks.py src/substrate/runtime/execution.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_conformance.py tests/kernel/test_runtime.py tests/kernel/test_resume.py tests/record/test_record_integrity.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files import the record exceptions from their home, and every command above returns 0.

## notes

- Inventory instances O7 (`record_checks.py:15`, cross-package: `conformance`) and O8 (`execution.py:17`, chunk 1's file).
- `record_checks.py` has no module docstring; that is the conformance chunk's instance, not this card's.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
