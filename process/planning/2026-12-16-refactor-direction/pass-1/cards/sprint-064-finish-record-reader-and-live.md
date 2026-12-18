# Sprint 064 — finish `record/record_reader.py` and `record/live.py`

---
id: 064
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/record_reader.py` and `src/substrate/record/live.py` import each name from its home and open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 004, 005, 012, 018, 078. **Card 061 follows this card.**

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors", "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/record/record_reader.py`
- `src/substrate/record/live.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- below the imports, `live.py` calls `read_all` of `record/utils.py` in place of its own copy, whose body is the same; nothing else changes there, and nothing in `record_reader.py`
- `exceptions.py`, `event/kinds.py`, `record/exceptions.py` and `record/utils.py` import nothing from `record/record_reader.py` or `record/live.py`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_reader.py`
- `src/substrate/record/live.py`

### Edits

`src/substrate/record/record_reader.py`, lines 3–8, old:

```python
"""The run record's reader: reading, recovery, and the hot segment's truncation
(technical spec §3, §5).

The manifest is ADVISORY; segments are AUTHORITATIVE. Every reader operates with the
manifest missing or stale (§3.5): the segment list is recoverable by globbing.
"""
```

New:

```python
"""Reads a run record's segments in seq order and recovers its hot segment's torn tail."""
```

`src/substrate/record/record_reader.py`, lines 18–21 of the file before this card, old:

```python
from .._support.errors import CRCMismatchError, RecordGapError, TornFrameError
from ..event import BlobRef
from . import framing
from .blobstore import BlobStore, fsync_dir
```

New:

```python
from ..event import BlobRef
from ..exceptions import CRCMismatchError, RecordGapError
from . import framing
from .blobstore import BlobStore
from .exceptions import TornFrameError
from .utils import fsync_dir
```

`src/substrate/record/live.py`, lines 3–25, old:

```python
"""Live attach — the read-only follower (technical §13, F-PERS-4).

`attach(root)` opens a run record that may still be growing and lets a reader follow it
as the writer appends. The follower's contract is satisfied BY CONSTRUCTION (F-PERS-4):

  - it NEVER opens any file for writing (read-only file modes only),
  - it NEVER takes the persistent-bus lock,
  - it NEVER signals the writer.

Sealed segments are read in full (immutable forever). A line in one that is cut short or fails its
checksum is damage wherever it stands, the last line too. The hot (`.open`) segment is
tailed: read complete newline-terminated lines, CRC-verify each (the same §3.3 check as
recovery), and IGNORE the trailing partial line (a frame the writer has not finished).
A complete line that fails its checksum with a good line after it is damage, never a line
still being written: the follower gives the frames before it and sets `damage` to the
message; a bad last line with nothing after it waits, as a torn tail does. At damage the follower
stops: it gives no later frame or segment, and every later read names the same line.
Change detection is polling: the hot segment is append-only, so `stat().st_size` growth
is a complete signal that there is more to read (`POLL_INTERVAL_MS`, default 100).

This module is the read path under `substrate tail` (F-CLI-5) and the live inspection
surfaces; it emits nothing to the bus (F-OBS-6) and mutates nothing on disk.
"""
```

New:

```python
"""A read-only follower that reads a run record while its writer may still be appending."""
```

`src/substrate/record/live.py`, lines 35–38 as card 018 leaves them, old:

```python
from .._support.errors import SegmentDamagedError
from .._support.kinds import RUN_FINALISED
from . import framing
from .record_reader import hot_segment, resolve_blob_payload, sealed_segments, segment_index
```

New:

```python
from ..event.kinds import RUN_FINALISED
from . import framing
from .exceptions import SegmentDamagedError
from .record_reader import hot_segment, resolve_blob_payload, sealed_segments, segment_index
from .utils import read_all
```

`src/substrate/record/live.py`, line 70 as card 018 leaves it, old:

```python
            window = _read_all(fd)
```

New:

```python
            window = read_all(fd)
```

`src/substrate/record/live.py`, lines 126–138, the end of the file as card 018 leaves it, old:

```python
def attach(
    root: Path | str, *, poll_ms: int = POLL_INTERVAL_MS, resolve_blobs: bool = False
) -> LiveRecord:
    return LiveRecord(root, poll_ms=poll_ms, resolve_blobs=resolve_blobs)


def _read_all(fd: int) -> bytes:
    chunks: list[bytes] = []
    while True:
        chunk = os.read(fd, 1 << 20)
        if not chunk:
            return b"".join(chunks)
        chunks.append(chunk)
```

New:

```python
def attach(
    root: Path | str, *, poll_ms: int = POLL_INTERVAL_MS, resolve_blobs: bool = False
) -> LiveRecord:
    return LiveRecord(root, poll_ms=poll_ms, resolve_blobs=resolve_blobs)
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/record/record_reader.py src/substrate/record/live.py'` returns 0
- `sh -c '! grep -rq --include="*.py" "_read_all" src/substrate'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_reader.py src/substrate/record/live.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_reader.py src/substrate/record/live.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/record_reader.py src/substrate/record/live.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/record_reader.py src/substrate/record/live.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/record_reader.py or record/live.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py tests/record/test_read_range.py tests/record/test_damage_inside_a_record.py tests/record/test_record_integrity.py tests/kernel/test_attach.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

substrate-ui imports `read_last_envelope` from `substrate.record.record_reader`; the path and the name stay. The `§` mark inside the message of `RecordGapError` is a string the program raises, not a docstring; it stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
