# Sprint 020 — `record/read_model.py` holds `INITIAL_TRIGGER_ID`

---
id: 020
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `INITIAL_TRIGGER_ID` from `src/substrate/_support/limits.py` to `src/substrate/record/read_model.py`. `_support/limits.py` re-exports it. The checkable property: the constant is defined once, in `record/read_model.py`.

## prerequisites

- 019

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/record/read_model.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the value is unchanged, so every recorded `trigger_id` is unchanged
- `read_model.py` imports `_support.kinds`, `_support.errors`, `runtime.lifecycle_events`, `event` and `record_reader`, none of which reaches `_support.limits`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/read_model.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/record/read_model.py`, lines 35–36, old:

```python
from .._support.limits import INITIAL_TRIGGER_ID
from .._support.kinds import (
```

New:

```python
from .._support.kinds import (
```

`src/substrate/record/read_model.py`, lines 47–50 of the file before this card, old:

```python
from .record_reader import _read_record_raw, resolve_blob_payload


class Explanation(Struct, frozen=True):
```

New:

```python
from .record_reader import _read_record_raw, resolve_blob_payload

INITIAL_TRIGGER_ID = "__initial__"


class Explanation(Struct, frozen=True):
```

`src/substrate/_support/limits.py`, lines 13–14 as card 019 leaves them, old:

```python
from ..record.live import POLL_INTERVAL_MS
from ..record.record_writer import SEGMENT_MAX_BYTES
```

New:

```python
from ..record.live import POLL_INTERVAL_MS
from ..record.read_model import INITIAL_TRIGGER_ID
from ..record.record_writer import SEGMENT_MAX_BYTES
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

- `grep -q '^INITIAL_TRIGGER_ID = "__initial__"$' src/substrate/record/read_model.py` returns 0
- `sh -c '! grep -q "^INITIAL_TRIGGER_ID" src/substrate/_support/limits.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/read_model.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/read_model.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/read_model.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_topology_manifest.py tests/record/test_record_read_model.py tests/record/test_narrate.py tests/record/test_inspect.py tests/kernel/test_runtime.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`INITIAL_TRIGGER_ID` lives in `record/read_model.py`, the old path gives the same value, and the checks return 0.

## notes

The `record-runtime` group finishes `record/read_model.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
