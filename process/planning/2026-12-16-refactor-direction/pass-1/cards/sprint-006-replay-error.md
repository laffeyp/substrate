# Sprint 006 — `record/exceptions.py` holds `ReplayError`

---
id: 006
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `ReplayError` from `src/substrate/record/replay.py` to `src/substrate/record/exceptions.py`. `record/replay.py` imports and re-exports it. The checkable property: `ReplayError` is defined once, in `record/exceptions.py`.

## prerequisites

- 005

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors"
- `src/substrate/record/exceptions.py`
- `src/substrate/record/replay.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `from substrate.record.replay import ReplayError` keeps working

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/exceptions.py`
- `src/substrate/record/replay.py`

### Edits

`src/substrate/record/exceptions.py`, the last three lines as card 005 leaves them, old:

```python
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )
```

New:

```python
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )


class ReplayError(SubstrateError):
    pass
```

`src/substrate/record/replay.py`, lines 39–51, old:

```python
from .._support.errors import CRCMismatchError, RecordIncompleteError, SubstrateError
from .blobstore import BlobStore
from .read_model import Record
from ..event import BlobRef

ReplayLevel = Literal["1", "2", "3a", "3b"]


class ReplayError(SubstrateError):
    pass


class HashMismatch(Struct, frozen=True):
```

New:

```python
from .._support.errors import CRCMismatchError, RecordIncompleteError
from .blobstore import BlobStore
from .exceptions import ReplayError as ReplayError
from .read_model import Record
from ..event import BlobRef

ReplayLevel = Literal["1", "2", "3a", "3b"]


class HashMismatch(Struct, frozen=True):
```

### Content assertions

- `grep -q "^class ReplayError" src/substrate/record/exceptions.py` returns 0
- `sh -c '! grep -q "^class ReplayError" src/substrate/record/replay.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/exceptions.py src/substrate/record/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/exceptions.py src/substrate/record/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/exceptions.py src/substrate/record/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/exceptions.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_replay.py tests/kernel/test_error_hierarchy.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`ReplayError` lives in `record/exceptions.py`, its old path gives the same class, and the checks return 0.

## notes

`record/exceptions.py` is finished here. The `record-runtime` group finishes `record/replay.py`. `ReplayError as ReplayError` is the explicit re-export `mypy --strict` asks for.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
