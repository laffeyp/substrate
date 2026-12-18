# Sprint 070 — finish `runtime/payload_resolution.py` and `runtime/producer_input.py`

---
id: 070
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/payload_resolution.py` and `src/substrate/runtime/producer_input.py` import each name from its home, and `payload_resolution.py` opens with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 003, 004, 009, 012, 019

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/runtime/producer_input.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes, so the same payloads go to the blob store
- `payload_resolution.py` imports `record` and `topology` for type checking only and never imports `producer_input.py`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/runtime/producer_input.py`

### Edits

`src/substrate/runtime/payload_resolution.py`, lines 3–10, old:

```python
"""Payload resolution: how a message the Bus took off its inbox becomes a frame's kind, schema,
producer and payloads (technical §3.7, §8.1).

A Producer emission is checked at the Bus boundary against the kinds and schemas its Producer
registered; a non-canonical or ill-typed one becomes a recorded ProducerEmittedInvalidEvent,
never a crash. A payload over BLOB_THRESHOLD_BYTES is written to the blob store ahead of its
frame, and the frame carries a BlobRef; the in-memory payload keeps the full data. Writes no
state of its own; the one side effect is `RecordWriter.put_blob`."""
```

New:

```python
"""How a message off the Bus inbox becomes a frame: its kind, schema, producer and payloads."""
```

`src/substrate/runtime/payload_resolution.py`, lines 19–25 as card 019 leaves them, old:

```python
from .._support.encoding import SafeCanonical, safe_raw, try_canonical
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_EMITTED_INVALID,
    InvalidReason,
    is_reserved,
)
```

New:

```python
from ..encoding import InvalidReason, SafeCanonical, safe_raw, try_canonical
from ..event.kinds import LIFECYCLE_SCHEMA_VERSION, PRODUCER_EMITTED_INVALID
from ..utils import is_reserved
```

`src/substrate/runtime/producer_input.py`, lines 12–15, old:

```python
from .._support.limits import BLOB_THRESHOLD_BYTES
from .._support.encoding import content_hash, try_canonical
from .._support.errors import InputTypeError
from ..record.inputs import check_input
```

New:

```python
from ..encoding import content_hash, try_canonical
from ..exceptions import InputTypeError
from ..record.inputs import check_input
from .payload_resolution import BLOB_THRESHOLD_BYTES
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/payload_resolution.py or runtime/producer_input.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py tests/kernel/test_input_isolation.py tests/kernel/test_input_check.py tests/kernel/test_runtime.py tests/record/test_blob_claim_check.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

The docstring of `producer_input.py` is already one sentence with no history, and it stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
