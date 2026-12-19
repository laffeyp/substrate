---
id: 007
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 007 — event payloads use the record writer's choice

## scope

`offload_payload` in `runtime/payload_resolution.py` calls `RecordWriter.offload` and makes no choice of its own. The module no longer defines `BLOB_THRESHOLD_BYTES`; it re-exports the one in `record/record_writer.py`.

## prerequisites

- 006 (adds `RecordWriter.offload` and the constant)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/record/record_writer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `offload_payload` returns the same pair: what the record holds, and the plain value.
- `from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES` keeps working.
- The run records do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/payload_resolution.py`

### Edits

**`src/substrate/runtime/payload_resolution.py`**, lines 16–22. Old:

```python
from ..event.lifecycle import InvalidReason, LifecycleEvent, ProducerEmittedInvalidEvent

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..topology.registration import Registration

BLOB_THRESHOLD_BYTES = 64 * 1024
```

New:

```python
from ..event.lifecycle import InvalidReason, LifecycleEvent, ProducerEmittedInvalidEvent
from ..record.record_writer import BLOB_THRESHOLD_BYTES as BLOB_THRESHOLD_BYTES, RecordWriter

if TYPE_CHECKING:
    from ..topology.registration import Registration
```

**`src/substrate/runtime/payload_resolution.py`**, lines 146–150 before the edit above, the end of the file. Old:

```python
def offload_payload(record: RecordWriter, sc: SafeCanonical) -> tuple[Any, Any]:
    if sc.nbytes <= BLOB_THRESHOLD_BYTES:
        return sc.builtins, sc.builtins
    blob_reference = record.put_blob(sc.raw_bytes)
    return {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}, sc.builtins
```

New:

```python
def offload_payload(record: RecordWriter, canonical: SafeCanonical) -> tuple[Any, Any]:
    stub = record.offload(canonical)
    recorded = canonical.builtins if stub is None else stub
    return recorded, canonical.builtins
```

### Content assertions

- `sh -c '! grep -nF "\$blob" src/substrate/runtime/payload_resolution.py'`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.record import record_writer; from substrate.runtime import payload_resolution; raise SystemExit(payload_resolution.BLOB_THRESHOLD_BYTES != record_writer.BLOB_THRESHOLD_BYTES)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/payload_resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_record_integrity.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_failure_frames.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the threshold and the stub's form are known in `record/record_writer.py`.
- 12: the function uses the existing `RecordWriter.offload`.
- 17: the parameter `sc` becomes `canonical`, the word its callers use.

## done criteria

`payload_resolution.py` names neither the threshold's value nor the stub's keys.

## notes

The file belongs to the group `run`, which dissolves it and quotes it as this card leaves it. Every caller passes the second argument by position (`payload_resolution.py:80,115,142`, `run_terminator.py:47`), so its new name breaks none.

`record_writer` can be imported at the top: nothing under `record/` but `record/projections/graph.py` imports `runtime/`, and `record/__init__.py` does not import `projections`, so no cycle forms. `external_event.py:30` in the same package imports it at the top today. The form `X as X` re-exports a name under `mypy --strict`, as `external_event.py:32` does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
