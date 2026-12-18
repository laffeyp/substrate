# Sprint 010 — `encoding.py` holds the JSON-safe range, and four unread limits go

---
id: 010
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `JSON_SAFE_INT_MAX` and `JSON_SAFE_INT_MIN` from `src/substrate/_support/limits.py` to `src/substrate/encoding.py`, and delete `ADMISSION_BOUND`, `FSYNC_INTERVAL_MS`, `SIDECAR_FLUSH_MS` and `WRITER_STATS_INTERVAL_MS`, which no code reads. `_support/limits.py` re-exports the two that move. The checkable property: `encoding.py` imports nothing from `_support`.

## prerequisites

- 009

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/encoding.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- of `substrate`, `encoding.py` imports only `exceptions`, so no import cycle passes through it

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/encoding.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/encoding.py`, lines 15–19 as card 009 leaves them, old:

```python
from .exceptions import NonCanonicalValueError
from ._support.limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN


class InvalidReason(StrEnum):
```

New:

```python
from .exceptions import NonCanonicalValueError

JSON_SAFE_INT_MAX = 2**53 - 1
JSON_SAFE_INT_MIN = -(2**53 - 1)


class InvalidReason(StrEnum):
```

`src/substrate/_support/limits.py`, lines 9–25, the end of the file, old:

```python
from __future__ import annotations

SEGMENT_MAX_BYTES = 64 * 1024 * 1024
FRAME_MAX_BYTES = 1 * 1024 * 1024
BLOB_THRESHOLD_BYTES = 64 * 1024
ADMISSION_BOUND = 1024
FSYNC_INTERVAL_MS = 100
BUDGET_US = 100
HYSTERESIS_K = 3
POLL_INTERVAL_MS = 100
SIDECAR_FLUSH_MS = 500
WRITER_STATS_INTERVAL_MS = 1000

JSON_SAFE_INT_MAX = 2**53 - 1
JSON_SAFE_INT_MIN = -(2**53 - 1)

INITIAL_TRIGGER_ID = "__initial__"
```

New:

```python
from __future__ import annotations

from ..encoding import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "BUDGET_US",
    "FRAME_MAX_BYTES",
    "HYSTERESIS_K",
    "INITIAL_TRIGGER_ID",
    "JSON_SAFE_INT_MAX",
    "JSON_SAFE_INT_MIN",
    "POLL_INTERVAL_MS",
    "SEGMENT_MAX_BYTES",
]

SEGMENT_MAX_BYTES = 64 * 1024 * 1024
FRAME_MAX_BYTES = 1 * 1024 * 1024
BLOB_THRESHOLD_BYTES = 64 * 1024
BUDGET_US = 100
HYSTERESIS_K = 3
POLL_INTERVAL_MS = 100

INITIAL_TRIGGER_ID = "__initial__"
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/encoding.py'` returns 0
- `sh -c '! git grep -qE "ADMISSION_BOUND|FSYNC_INTERVAL_MS|SIDECAR_FLUSH_MS|WRITER_STATS_INTERVAL_MS" -- src tests research scripts'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/encoding.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/encoding.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/encoding.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[encoding.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_encoding.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_runtime.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`encoding.py` is complete, the four unread constants are gone, and the checks return 0.

## notes

`encoding.py` is finished here: no later card changes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
