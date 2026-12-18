# Sprint 346 — the package root imports the record's exceptions from their home

```yaml
---
id: 346
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–345 leave it.

## scope

In `src/substrate/__init__.py`, import the thirteen record exceptions (`ReplayError` included) from `.record.exceptions`, and keep importing from `.exceptions` only the six names that live there. The property to check: `substrate.__all__` is unchanged and each of the thirteen names is the object `substrate.record.exceptions` defines.

## prerequisites

- 339, 340

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/__init__.py` (244 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- `__all__` (lines 126–244) is not touched; it keeps 117 names.
- No other import line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`

### Steps

1. Change line 97 first.

   Old:

```python
from .record.replay import ReplayError, ReplayResult, assert_replayable, replay
```

   New:

```python
from .record.replay import ReplayResult, assert_replayable, replay
```

2. Replace lines 17–36.

   Old:

```python
from .exceptions import (
    BusLockedError,
    CRCMismatchError,
    EmbeddedRunFailed,
    FrameTooLargeError,
    FsyncError,
    InnerRootRequired,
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
```

   New:

```python
from .exceptions import (
    EmbeddedRunFailed,
    InnerRootRequired,
    InputTypeError,
    ReentrantAppendError,
    SubstrateError,
    describe_error,
)
from .record.exceptions import (
    BusLockedError,
    CRCMismatchError,
    FrameTooLargeError,
    FsyncError,
    ProducerNotFound,
    RecordGapError,
    RecordIncompleteError,
    ReplayError,
    SegmentDamagedError,
    SequenceOutOfRange,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedPlatformError,
)
```

### Content assertions

- `grep -qxF 'from .record.exceptions import (' src/substrate/__init__.py` returns 0.
- `grep -qxF 'from .record.replay import ReplayResult, assert_replayable, replay' src/substrate/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.record.exceptions as e; names = ['BusLockedError','CRCMismatchError','FrameTooLargeError','FsyncError','ProducerNotFound','RecordGapError','RecordIncompleteError','ReplayError','SegmentDamagedError','SequenceOutOfRange','TornFrameError','UnsupportedFrameVersion','UnsupportedPlatformError']; assert all(getattr(substrate, n) is getattr(e, n) and n in substrate.__all__ for n in names); assert len(substrate.__all__) == 117"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_error_hierarchy.py tests/record/test_unsupported_frame_version.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

The root imports the record exceptions from `record/exceptions.py`, its public surface is unchanged, and every command above returns 0.

## notes

- Inventory instances O1 (`__init__.py:17-36`) and O2 (`__init__.py:97`, `ReplayError`). The file is chunk 1's; no other second-half card changes these lines.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
