# Sprint 061 — finish `record/blobstore.py` and `record/framing.py`

---
id: 061
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/blobstore.py` and `src/substrate/record/framing.py` import each name from its home and open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 004, 005, 008, 016, 063, 064, 078. **Built after 064.**

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors", "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/record/blobstore.py`
- `src/substrate/record/framing.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes, so every frame and blob has the same bytes
- after cards 063 and 064 no module imports `fsync_dir` from `blobstore.py`, so its re-export becomes a plain import
- `exceptions.py`, `encoding.py`, `record/exceptions.py` and `record/utils.py` import nothing from `record/blobstore.py` or `record/framing.py`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/blobstore.py`
- `src/substrate/record/framing.py`

### Edits

`src/substrate/record/blobstore.py`, lines 3–11, old:

```python
"""Content-addressed blob store for oversized payloads (technical spec §3.7).

Payloads whose canonical encoding exceeds BLOB_THRESHOLD_BYTES are stored here and
referenced from the envelope as {"$blob": "sha256:<hex>", "bytes": n}. Rules:
write-ahead (the blob is fsynced BEFORE the referencing frame is appended); immutable
(a second write to an existing hash is skipped after a size check — dedup); the path
is derived from the hash ONLY (no user-controlled string ever becomes a path
component, §17); a two-level fan-out keeps directories small.
"""
```

New:

```python
"""The run record's content-addressed store for oversized payloads and images."""
```

`src/substrate/record/blobstore.py`, lines 20–22 as card 078 leaves them, old:

```python
from .._support.errors import CRCMismatchError
from ..event import BlobRef
from .utils import fsync_dir as fsync_dir, read_all
```

New:

```python
from ..event import BlobRef
from ..exceptions import CRCMismatchError
from .utils import fsync_dir, read_all
```

`src/substrate/record/framing.py`, lines 3–21, old:

```python
"""The frame format and torn-tail recovery (technical spec §3.3).

One event = one frame = one line. Two canonical forms exist per event and MUST be
kept distinct (§3.3):

  B_hash  — canonical bytes of the envelope WITHOUT `crc`. What content hashes and
            the crc are computed over.
  B_disk  — canonical bytes of the envelope WITH `crc` added. What lands on disk,
            what readers see, what `tail` displays. Under JCS key ordering `crc`
            lands at a deterministic position.

CRC32 (zlib polynomial, 8 lowercase hex digits) is a torn-write integrity check,
NOT authenticity; content hashes (sha256) do identity work. Recovery proves each
line independently. The first line that is unterminated, unparseable, or crc-mismatched
is the cut point, and everything before it is intact by construction, when no complete
line after it passes its checksum: a crash cut the last write short and nothing follows.
A bad line with a good line after it is damage, not a torn tail; recovery raises
SegmentDamagedError and cuts nothing.
"""
```

New:

```python
"""One frame per line of the run record: its CRC, its check, and torn-tail recovery."""
```

`src/substrate/record/framing.py`, lines 31–37 as card 016 leaves them, old:

```python
from .._support.encoding import to_canonical_builtins
from .._support.errors import (
    CRCMismatchError,
    FrameTooLargeError,
    SegmentDamagedError,
    TornFrameError,
)
```

New:

```python
from ..encoding import to_canonical_builtins
from ..exceptions import CRCMismatchError
from .exceptions import FrameTooLargeError, SegmentDamagedError, TornFrameError
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/record/blobstore.py src/substrate/record/framing.py'` returns 0
- `sh -c '! grep -rqE --include="*.py" "blobstore import .*fsync_dir" src/substrate'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/blobstore.py src/substrate/record/framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/blobstore.py src/substrate/record/framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/blobstore.py src/substrate/record/framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/blobstore.py src/substrate/record/framing.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/blobstore.py or record/framing.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_framing.py tests/record/test_blob_path_traversal.py tests/record/test_blob_claim_check.py tests/record/test_damage_inside_a_record.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

The `§` marks inside error messages are strings the program raises, not docstrings; they stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
