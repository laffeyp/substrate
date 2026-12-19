---
id: 011
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 011 — the faces of `event/` and `record/` state the new names

## scope

`event/__init__.py` exports `recorded_kind`. `record/__init__.py` exports `BLOB_THRESHOLD_BYTES` and `UnsupportedFrameVersionError`. Every name either face has today stays.

## prerequisites

- 002 (adds `UnsupportedFrameVersionError`)
- 006 (puts `BLOB_THRESHOLD_BYTES` in `record/record_writer.py`)
- 009 (adds `recorded_kind`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"
- `src/substrate/event/__init__.py`
- `src/substrate/record/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Neither face loses a name.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/__init__.py`
- `src/substrate/record/__init__.py`

### Edits

**`src/substrate/event/__init__.py`**, lines 23–25. Old:

```python
    is_reserved,
    lifecycle_schema,
)
```

New:

```python
    is_reserved,
    lifecycle_schema,
    recorded_kind,
)
```

**`src/substrate/event/__init__.py`**, lines 94–96 before the edit above, the end of the file. Old:

```python
    "is_reserved",
    "lifecycle_schema",
]
```

New:

```python
    "is_reserved",
    "lifecycle_schema",
    "recorded_kind",
]
```

**`src/substrate/record/__init__.py`**, lines 11–13. Old:

```python
    TornFrameError,
    UnsupportedFrameVersion,
)
```

New:

```python
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedFrameVersionError,
)
```

**`src/substrate/record/__init__.py`**, line 31 before the edit above. Old:

```python
from .record_writer import Always, FsyncPolicy, Interval, NoFsync, RecordWriter
```

New:

```python
from .record_writer import (
    BLOB_THRESHOLD_BYTES,
    Always,
    FsyncPolicy,
    Interval,
    NoFsync,
    RecordWriter,
)
```

**`src/substrate/record/__init__.py`**, lines 35–37 before the edits above. Old:

```python
__all__ = [
    "Always",
    "BlobStore",
```

New:

```python
__all__ = [
    "Always",
    "BLOB_THRESHOLD_BYTES",
    "BlobStore",
```

**`src/substrate/record/__init__.py`**, lines 55–56 before the edits above. Old:

```python
    "UnsupportedFrameVersion",
    "WriterStatsSidecar",
```

New:

```python
    "UnsupportedFrameVersion",
    "UnsupportedFrameVersionError",
    "WriterStatsSidecar",
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate import event, record; raise SystemExit('recorded_kind' not in event.__all__ or not {'BLOB_THRESHOLD_BYTES', 'UnsupportedFrameVersionError'} <= set(record.__all__))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/__init__.py src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/__init__.py src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/event tests/record/test_unsupported_frame_version.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a package states its public names; code outside `event/` and `record/` imports all three.

## done criteria

The two faces state the three names.

## notes

`Subscription` stays in the face of `event/`: other groups' files import it until they are carded, and substrate-ui's `substrate_boundary.py:16` imports it until pass 5.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
