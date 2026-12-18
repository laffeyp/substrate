# Sprint 020 — `runtime/lifecycle_events.py` holds `INITIAL_TRIGGER_ID`

---
id: 020
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `INITIAL_TRIGGER_ID` from `src/substrate/_support/limits.py` to `src/substrate/runtime/lifecycle_events.py`, which defines `TriggerFired`, the event whose `trigger_id` takes the value. `_support/limits.py` re-exports it. The checkable property: the constant is defined once, in `runtime/lifecycle_events.py`.

## prerequisites

- 014, 019

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/runtime/lifecycle_events.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the value is unchanged, so every recorded `trigger_id` is unchanged
- since card 014 `lifecycle_events.py` imports only `encoding`, `event` and `event.kinds`, none of which reaches `_support.limits`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/lifecycle_events.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/runtime/lifecycle_events.py`, lines 67–71 as card 014 leaves them, old:

```python
    TRIGGER_FIRED,
)


class RunFailureReason(StrEnum):
```

New:

```python
    TRIGGER_FIRED,
)

INITIAL_TRIGGER_ID = "__initial__"


class RunFailureReason(StrEnum):
```

`src/substrate/_support/limits.py`, lines 14–15 as card 019 leaves them, old:

```python
from ..record.record_writer import SEGMENT_MAX_BYTES
from ..runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from ..record.record_writer import SEGMENT_MAX_BYTES
from ..runtime.lifecycle_events import INITIAL_TRIGGER_ID
from ..runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

`src/substrate/_support/limits.py`, lines 29–32, the end of the file as card 019 leaves it, old:

```python
BUDGET_US = 100
HYSTERESIS_K = 3

INITIAL_TRIGGER_ID = "__initial__"
```

New:

```python
BUDGET_US = 100
HYSTERESIS_K = 3
```

### Content assertions

- `grep -q '^INITIAL_TRIGGER_ID = "__initial__"$' src/substrate/runtime/lifecycle_events.py` returns 0
- `sh -c '! grep -q "^INITIAL_TRIGGER_ID" src/substrate/_support/limits.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/lifecycle_events.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/lifecycle_events.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/lifecycle_events.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_topology_manifest.py tests/record/test_record_read_model.py tests/record/test_narrate.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_runtime.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`INITIAL_TRIGGER_ID` lives in `runtime/lifecycle_events.py`, the old path gives the same value, and the checks return 0.

## notes

`record/read_model.py`, `record/projections/narration.py` and `runtime/run_start.py` still import the constant from `_support.limits`. The `record-runtime` group changes those imports and finishes `lifecycle_events.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
