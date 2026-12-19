---
id: 008
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 008 — Producer inputs and outside events use the record writer's choice

## scope

`producer_input` calls `RecordWriter.offload`, and `append_at_rest` calls `offload_payload`. Neither compares a size with the threshold or writes a blob stub. The choice between a frame and a blob is then written once, in `record/record_writer.py`.

## prerequisites

- 006 (adds `RecordWriter.offload`)
- 007 (`offload_payload` uses it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/runtime/producer_input.py`
- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/record/record_writer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Exactly one of `resolved_input` and `input_blob` is set in a `ProducerInput`.
- The run records do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/producer_input.py`
- `src/substrate/runtime/external_event.py`

### Edits

**`src/substrate/runtime/producer_input.py`**, lines 15–16. Old:

```python
from ..record.inputs import check_input
from .payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from ..record.inputs import check_input
```

**`src/substrate/runtime/producer_input.py`**, lines 41–53 before the edit above. Old:

```python
    resolved_input: Any | UnsetType = UNSET
    input_blob: Any | UnsetType = UNSET
    if canonical.nbytes <= BLOB_THRESHOLD_BYTES:
        resolved_input = canonical.builtins
    else:
        blob_reference = record.put_blob(canonical.raw_bytes)
        input_blob = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
    return ProducerInput(
        resolved_input=resolved_input,
        input_blob=input_blob,
        sha256=canonical.hash,
        copy=_decode_copy(canonical, resolved),
    )
```

New:

```python
    stub = record.offload(canonical)
    return ProducerInput(
        resolved_input=canonical.builtins if stub is None else UNSET,
        input_blob=UNSET if stub is None else stub,
        sha256=canonical.hash,
        copy=_decode_copy(canonical, resolved),
    )
```

**`src/substrate/runtime/external_event.py`**, line 33. Old:

```python
from .payload_resolution import BLOB_THRESHOLD_BYTES, ResolvedEvent, resolve_lifecycle
```

New:

```python
from .payload_resolution import ResolvedEvent, offload_payload, resolve_lifecycle
```

**`src/substrate/runtime/external_event.py`**, lines 141–152. Old:

```python
            if canonical.nbytes <= BLOB_THRESHOLD_BYTES:
                recorded_payload: Any = canonical.builtins
            else:
                blob_reference = record.put_blob(canonical.raw_bytes)
                recorded_payload = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
            added = ResolvedEvent(
                kind=external.kind,
                schema=lifecycle_schema(external.kind),
                producer=None,
                recorded_payload=recorded_payload,
                live_payload=canonical.builtins,
            )
```

New:

```python
            recorded_payload, live_payload = offload_payload(record, canonical)
            added = ResolvedEvent(
                kind=external.kind,
                schema=lifecycle_schema(external.kind),
                producer=None,
                recorded_payload=recorded_payload,
                live_payload=live_payload,
            )
```

### Content assertions

- `sh -c '! git grep -nF "\"\$blob\": " -- src/substrate/runtime'`
- `sh -c '! git grep -nE "nbytes (<=|>) " -- src/substrate ":!src/substrate/record/record_writer.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/producer_input.py src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/producer_input.py src/substrate/runtime/external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_append_at_rest.py tests/runtime/test_input_isolation.py tests/runtime/test_robustness_storage_and_cooldown.py tests/record/test_replay.py tests/record/test_input_check.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: one method knows the threshold and the stub's form.
- 12: the two functions use `RecordWriter.offload` and `offload_payload`, which exist.

## done criteria

No module of `runtime/` writes a blob stub, and no code outside `record/record_writer.py` compares a size with the threshold.

## notes

`tools/image_tools.py:82` writes a dict with a `"$blob"` key too. It is a tool's answer, with the image's width and height, and always goes to the store, so it makes no choice and stays. Both files belong to the group `run`, which quotes them as this card leaves them. `Any` and `UNSET` are still used in both places that import them. `test_robustness_storage_and_cooldown.py:79` reads an offloaded input from a record, and `test_append_at_rest.py:79` appends an oversized event.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
