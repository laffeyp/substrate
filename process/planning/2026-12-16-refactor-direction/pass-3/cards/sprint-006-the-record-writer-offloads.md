---
id: 006
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 006 — the record writer decides what goes to the blob store

## scope

`RecordWriter` gains `offload(canonical)`. It returns `None` for a value small enough to be written in its frame; for a larger one it writes the bytes to the blob store and returns the stub that stands for them. `BLOB_THRESHOLD_BYTES`, which the choice reads, is defined beside it in `record/record_writer.py`. Two tests cover the two answers.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/record/record_writer.py`
- `src/substrate/record/record_reader.py`
- `src/substrate/encoding.py`
- `src/substrate/runtime/payload_resolution.py`
- `tests/record/test_record_writer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The threshold is `64 * 1024`, and a value of exactly that size stays in its frame.
- The stub is `{"$blob": <sha256>, "bytes": <size>}`, which `resolve_blob_payload` reads.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_writer.py`
- `tests/record/test_record_writer.py`

### Edits

**`src/substrate/record/record_writer.py`**, lines 15–16. Old:

```python
from ..event import BlobRef, Event
from ..exceptions import FsyncError
```

New:

```python
from ..encoding import SafeCanonical
from ..event import BlobRef, Event
from ..exceptions import FsyncError
```

**`src/substrate/record/record_writer.py`**, line 27 before the edit above. Old:

```python
SEGMENT_MAX_BYTES = 64 * 1024 * 1024
```

New:

```python
BLOB_THRESHOLD_BYTES = 64 * 1024
SEGMENT_MAX_BYTES = 64 * 1024 * 1024
```

**`src/substrate/record/record_writer.py`**, lines 107–108 before the edits above. Old:

```python
    def put_blob(self, data: bytes) -> BlobRef:
        return self.blobs.put(data)
```

New:

```python
    def put_blob(self, data: bytes) -> BlobRef:
        return self.blobs.put(data)

    def offload(self, canonical: SafeCanonical) -> dict[str, str | int] | None:
        if canonical.nbytes <= BLOB_THRESHOLD_BYTES:
            return None
        blob_reference = self.put_blob(canonical.raw_bytes)
        return {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
```

**`tests/record/test_record_writer.py`**, lines 3–11. Old:

```python
"""Tests the record writer: segment rolling, torn-tail recovery, and gaps found on read."""

import pytest

import substrate.record.record_writer as record
from substrate.event import Event
from substrate.exceptions import RecordGapError
from substrate.record.record_reader import read_record, recover_open_segment
from substrate.record.record_writer import Always, RecordWriter
```

New:

```python
"""Tests the record writer: segment rolling, offloading, torn-tail recovery, and gaps on read."""

import pytest

import substrate.record.record_writer as record
from substrate.encoding import try_canonical
from substrate.event import Event
from substrate.exceptions import RecordGapError
from substrate.record.record_reader import (
    read_record,
    recover_open_segment,
    resolve_blob_payload,
)
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, Always, RecordWriter
```

**`tests/record/test_record_writer.py`**, lines 89–92 before the edit above, the end of the file. Old:

```python
    assert len(sealed) >= 2, "expected multiple sealed segments"
    sealed[0].unlink()
    with pytest.raises(RecordGapError):
        list(read_record(tmp_path))
```

New:

```python
    assert len(sealed) >= 2, "expected multiple sealed segments"
    sealed[0].unlink()
    with pytest.raises(RecordGapError):
        list(read_record(tmp_path))


def _text_of_canonical_size(nbytes):
    return "x" * (nbytes - len('""'))


def test_a_value_at_the_threshold_is_not_offloaded(tmp_path):
    writer = RecordWriter(tmp_path)

    stub = writer.offload(try_canonical(_text_of_canonical_size(BLOB_THRESHOLD_BYTES)))
    writer.close()

    assert stub is None


def test_a_value_over_the_threshold_is_offloaded_and_its_stub_resolves(tmp_path):
    text = _text_of_canonical_size(BLOB_THRESHOLD_BYTES + 1)
    writer = RecordWriter(tmp_path)

    stub = writer.offload(try_canonical(text))
    writer.close()

    assert stub is not None
    assert stub["bytes"] == BLOB_THRESHOLD_BYTES + 1
    assert resolve_blob_payload(stub, tmp_path) == text
```

### Content assertions

- `grep -q "^BLOB_THRESHOLD_BYTES = 64 \* 1024$" src/substrate/record/record_writer.py`
- `grep -q "def offload(self, canonical: SafeCanonical) -> dict\[str, str | int\] | None:" src/substrate/record/record_writer.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_writer.py tests/record/test_record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_writer.py tests/record/test_record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_writer.py tests/test_structure.py` returns 0

## observation contract

None; no run calls the method until card 007.

## rules

- 7: the constant is in the module it configures.
- 11: the choice and the stub's form are behind one method; a caller learns only whether a stub stands for the value.
- 12: the method uses the existing `put_blob`; the tests use `try_canonical` and `resolve_blob_payload`.
- 17: "offload" is the word the code has, `offload_payload`.
- 21: each test reads as setup, action, result, through the writer and the reader.

## done criteria

`RecordWriter.offload` makes the choice between a frame and a blob, and both answers are tested.

## notes

The choice goes to the writer because the run record owns the blob store and already holds the code that reads the stub, `resolve_blob_payload`. The method returns `None` and not the plain value, because `TriggerFired` records an input and a stub under two different keys, so its caller must know which one it has. Until card 007 the constant is defined in `runtime/payload_resolution.py` too, with the same value.

The canonical form of a text of plain letters is the text between two quotes, which is why the test helper takes two bytes off.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
