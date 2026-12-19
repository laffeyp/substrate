---
id: 014
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 014 — the record-integrity test imports the threshold from its new home

## scope

`tests/record/test_record_integrity.py` imports `BLOB_THRESHOLD_BYTES` from `substrate.record.record_writer`. No test under `tests/record/` then imports it from `runtime/`.

## prerequisites

- 006 (puts `BLOB_THRESHOLD_BYTES` in `record/record_writer.py`)
- 012, 013 (move the other three tests, which the assertion reads)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_record_integrity.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the import line changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_integrity.py`

### Edits

**`tests/record/test_record_integrity.py`**, line 29. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

### Content assertions

- `sh -c '! git grep -n "payload_resolution" -- tests/record'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_integrity.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_integrity.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the test names the module that holds the constant.

## done criteria

No file under `tests/record/` imports from `runtime/payload_resolution.py`.

## notes

The file's one import inside a function, at line 88, is as it was; rule 21 reaches the tests in pass 5.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
