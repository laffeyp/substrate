# Sprint 016 — `record/framing.py` holds `FRAME_MAX_BYTES`

---
id: 016
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `FRAME_MAX_BYTES` from `src/substrate/_support/limits.py` to `src/substrate/record/framing.py`, the one module that reads it. `_support/limits.py` re-exports it. The checkable property: the constant is defined once, in `record/framing.py`.

## prerequisites

- 005, 010

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/record/framing.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the value is unchanged
- `record/framing.py` imports `_support.encoding` and `_support.errors`, neither of which reaches `_support.limits`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/framing.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/record/framing.py`, lines 31–41, old:

```python
from .._support.limits import FRAME_MAX_BYTES
from .._support.encoding import to_canonical_builtins
from .._support.errors import (
    CRCMismatchError,
    FrameTooLargeError,
    SegmentDamagedError,
    TornFrameError,
)


def _crc8(data: bytes) -> str:
```

New:

```python
from .._support.encoding import to_canonical_builtins
from .._support.errors import (
    CRCMismatchError,
    FrameTooLargeError,
    SegmentDamagedError,
    TornFrameError,
)

FRAME_MAX_BYTES = 1 * 1024 * 1024


def _crc8(data: bytes) -> str:
```

`src/substrate/_support/limits.py`, line 11 as card 010 leaves it, old:

```python
from ..encoding import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
```

New:

```python
from ..encoding import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from ..record.framing import FRAME_MAX_BYTES
```

`src/substrate/_support/limits.py`, lines 25–27 as card 010 leaves them, old:

```python
SEGMENT_MAX_BYTES = 64 * 1024 * 1024
FRAME_MAX_BYTES = 1 * 1024 * 1024
BLOB_THRESHOLD_BYTES = 64 * 1024
```

New:

```python
SEGMENT_MAX_BYTES = 64 * 1024 * 1024
BLOB_THRESHOLD_BYTES = 64 * 1024
```

### Content assertions

- `grep -q "^FRAME_MAX_BYTES = 1 \* 1024 \* 1024$" src/substrate/record/framing.py` returns 0
- `sh -c '! grep -q "^FRAME_MAX_BYTES" src/substrate/_support/limits.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/framing.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/framing.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/framing.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_framing.py tests/record/test_damage_inside_a_record.py tests/record/test_blob_claim_check.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`FRAME_MAX_BYTES` lives in `record/framing.py`, the old path gives the same value, and the checks return 0.

## notes

The `record-runtime` group finishes `record/framing.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
