# Sprint 017 — `record/record_writer.py` holds `SEGMENT_MAX_BYTES`

---
id: 017
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `SEGMENT_MAX_BYTES` from `src/substrate/_support/limits.py` to `src/substrate/record/record_writer.py`, the one module that reads it. `_support/limits.py` re-exports it. The checkable property: the constant is defined once, in `record/record_writer.py`.

## prerequisites

- 016

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/record/record_writer.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the value is unchanged
- `record_writer.py` imports `_support.errors`, `event`, `framing`, `blobstore` and `record_reader`, none of which reaches `_support.limits`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_writer.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/record/record_writer.py`, lines 34–42, old:

```python
from .._support.limits import SEGMENT_MAX_BYTES
from .._support.errors import FsyncError
from ..event import BlobRef
from . import framing
from .blobstore import BlobStore, fsync_dir
from .record_reader import hot_segment, sealed_segments, segment_index


class NoFsync(Struct, frozen=True):
```

New:

```python
from .._support.errors import FsyncError
from ..event import BlobRef
from . import framing
from .blobstore import BlobStore, fsync_dir
from .record_reader import hot_segment, sealed_segments, segment_index

SEGMENT_MAX_BYTES = 64 * 1024 * 1024


class NoFsync(Struct, frozen=True):
```

`src/substrate/_support/limits.py`, line 12 as card 016 leaves it, old:

```python
from ..record.framing import FRAME_MAX_BYTES
```

New:

```python
from ..record.framing import FRAME_MAX_BYTES
from ..record.record_writer import SEGMENT_MAX_BYTES
```

`src/substrate/_support/limits.py`, lines 26–27 as card 016 leaves them, old:

```python
SEGMENT_MAX_BYTES = 64 * 1024 * 1024
BLOB_THRESHOLD_BYTES = 64 * 1024
```

New:

```python
BLOB_THRESHOLD_BYTES = 64 * 1024
```

### Content assertions

- `grep -q "^SEGMENT_MAX_BYTES = 64 \* 1024 \* 1024$" src/substrate/record/record_writer.py` returns 0
- `sh -c '! grep -q "^SEGMENT_MAX_BYTES" src/substrate/_support/limits.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_writer.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_writer.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/record_writer.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_writer.py tests/record/test_read_range.py tests/record/test_damage_inside_a_record.py tests/kernel/test_attach.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`SEGMENT_MAX_BYTES` lives in `record/record_writer.py`, the old path gives the same value, and the checks return 0.

## notes

Four test files patch `SEGMENT_MAX_BYTES` on `record_writer`, the module that reads it; the patches still take effect. The `record-runtime` group finishes the module.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
