# Sprint 018 — `record/live.py` holds `POLL_INTERVAL_MS`

---
id: 018
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `POLL_INTERVAL_MS` from `src/substrate/_support/limits.py` to `src/substrate/record/live.py`, the one module that reads it. `_support/limits.py` re-exports it. The checkable property: the constant is defined once, in `record/live.py`.

## prerequisites

- 014, 017

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/record/live.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the value is unchanged
- `live.py` imports `_support.errors`, `_support.kinds`, `framing` and `record_reader`, none of which reaches `_support.limits`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/live.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/record/live.py`, lines 35–42, old:

```python
from .._support.limits import POLL_INTERVAL_MS
from .._support.errors import SegmentDamagedError
from .._support.kinds import RUN_FINALISED
from . import framing
from .record_reader import hot_segment, resolve_blob_payload, sealed_segments, segment_index


class LiveRecord:
```

New:

```python
from .._support.errors import SegmentDamagedError
from .._support.kinds import RUN_FINALISED
from . import framing
from .record_reader import hot_segment, resolve_blob_payload, sealed_segments, segment_index

POLL_INTERVAL_MS = 100


class LiveRecord:
```

`src/substrate/_support/limits.py`, lines 12–13 as card 017 leaves them, old:

```python
from ..record.framing import FRAME_MAX_BYTES
from ..record.record_writer import SEGMENT_MAX_BYTES
```

New:

```python
from ..record.framing import FRAME_MAX_BYTES
from ..record.live import POLL_INTERVAL_MS
from ..record.record_writer import SEGMENT_MAX_BYTES
```

`src/substrate/_support/limits.py`, lines 27–32, the end of the file as card 017 leaves it, old:

```python
BLOB_THRESHOLD_BYTES = 64 * 1024
BUDGET_US = 100
HYSTERESIS_K = 3
POLL_INTERVAL_MS = 100

INITIAL_TRIGGER_ID = "__initial__"
```

New:

```python
BLOB_THRESHOLD_BYTES = 64 * 1024
BUDGET_US = 100
HYSTERESIS_K = 3

INITIAL_TRIGGER_ID = "__initial__"
```

### Content assertions

- `grep -q "^POLL_INTERVAL_MS = 100$" src/substrate/record/live.py` returns 0
- `sh -c '! grep -q "^POLL_INTERVAL_MS" src/substrate/_support/limits.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/live.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/live.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/live.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_attach.py tests/record/test_damage_inside_a_record.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`POLL_INTERVAL_MS` lives in `record/live.py`, the old path gives the same value, and the checks return 0.

## notes

The `record-runtime` group finishes `record/live.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
