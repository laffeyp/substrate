---
id: 141
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 141 — the last two test files take the threshold from the record

## scope

`tests/runtime/test_robustness_ingestion.py` and `tests/runtime/test_robustness_storage_and_cooldown.py` import `BLOB_THRESHOLD_BYTES` from `record/record_writer.py`. No file outside `runtime/` then names `runtime/payload_resolution.py`.

## prerequisites

- 012, 013, 014, 015 (move the importers in `tests/record/` and `src/substrate/__init__.py`)
- 140 (moves the first two here)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_robustness_ingestion.py`
- `tests/runtime/test_robustness_storage_and_cooldown.py`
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

- `tests/runtime/test_robustness_ingestion.py`
- `tests/runtime/test_robustness_storage_and_cooldown.py`

### Edits

**`tests/runtime/test_robustness_ingestion.py`**, lines 7–9. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.encoding import EncodingFailure, safe_raw, try_canonical
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.encoding import EncodingFailure, safe_raw, try_canonical
from substrate.record.record_reader import read_record
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

**`tests/runtime/test_robustness_storage_and_cooldown.py`**, lines 7–9. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.exceptions import BusLockedError
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.exceptions import BusLockedError
from substrate.record.record_reader import read_record
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

### Content assertions

- `sh -c '! git grep -n "payload_resolution" -- src tests research scripts ":!src/substrate/runtime"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 7: the constant is read from the module it configures.

## done criteria

`runtime/payload_resolution.py` has no importer outside `runtime/`.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
