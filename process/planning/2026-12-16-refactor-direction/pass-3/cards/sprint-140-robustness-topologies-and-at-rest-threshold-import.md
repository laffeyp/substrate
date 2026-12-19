---
id: 140
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 140 — two runtime test files take the threshold from the record

## scope

`tests/runtime/robustness_topologies.py` and `tests/runtime/test_append_at_rest.py` import `BLOB_THRESHOLD_BYTES` from `record/record_writer.py`, where it is defined.

## prerequisites

- 006 (defines the constant there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/robustness_topologies.py`
- `tests/runtime/test_append_at_rest.py`
- `src/substrate/record/record_writer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test changes but for its import.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/robustness_topologies.py`
- `tests/runtime/test_append_at_rest.py`

### Edits

**`tests/runtime/robustness_topologies.py`**, line 11. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

**`tests/runtime/test_append_at_rest.py`**, line 14. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

### Content assertions

- `sh -c '! grep -n "payload_resolution" tests/runtime/robustness_topologies.py tests/runtime/test_append_at_rest.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/robustness_topologies.py tests/runtime/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/robustness_topologies.py tests/runtime/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_append_at_rest.py tests/runtime/test_robustness_failures.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 7: the constant is read from the module it configures.

## done criteria

Neither file names `payload_resolution`.

## notes

`DECK-record.md` leaves these imports to this group.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
