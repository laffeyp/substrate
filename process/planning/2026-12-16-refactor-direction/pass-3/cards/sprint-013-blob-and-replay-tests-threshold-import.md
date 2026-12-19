---
id: 013
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 013 — the blob and replay tests import the threshold from its new home

## scope

`tests/record/test_blob_claim_check.py` and `tests/record/test_replay.py` import `BLOB_THRESHOLD_BYTES` from `substrate.record.record_writer`.

## prerequisites

- 006 (puts `BLOB_THRESHOLD_BYTES` in `record/record_writer.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_blob_claim_check.py`
- `tests/record/test_replay.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the import line changes in each file.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_blob_claim_check.py`
- `tests/record/test_replay.py`

### Edits

**`tests/record/test_blob_claim_check.py`**, line 13. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

**`tests/record/test_replay.py`**, line 16. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

### Content assertions

- `sh -c '! grep -n "payload_resolution" tests/record/test_blob_claim_check.py tests/record/test_replay.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_blob_claim_check.py tests/record/test_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_blob_claim_check.py tests/record/test_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_replay.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the tests name the module that holds the constant.

## done criteria

Neither file imports from `runtime/payload_resolution.py`.

## notes

Four more tests under `tests/runtime/` import the constant from the old path, which still gives it; they belong to the group `run`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
