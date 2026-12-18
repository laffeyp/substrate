# Sprint 355 — the integrity and read-model tests import the record's exceptions

```yaml
---
id: 355
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–354 leave it.

## scope

In `tests/record/test_record_integrity.py` and `tests/record/test_record_read_model.py`, import the record exceptions from `substrate.record.exceptions`. The property to check: neither file imports from `substrate.exceptions`, and both pass.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_record_integrity.py` (186 lines)
- `tests/record/test_record_read_model.py` (175 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- No test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_integrity.py`
- `tests/record/test_record_read_model.py`

### Steps

1. In `tests/record/test_record_integrity.py`, change line 21.

   Old:

```python
from substrate.exceptions import FrameTooLargeError
```

   New:

```python
from substrate.record.exceptions import FrameTooLargeError
```

2. In `tests/record/test_record_read_model.py`, change line 24.

   Old:

```python
from substrate.exceptions import ProducerNotFound
```

   New:

```python
from substrate.record.exceptions import ProducerNotFound
```

### Content assertions

- `grep -qxF 'from substrate.record.exceptions import FrameTooLargeError' tests/record/test_record_integrity.py` returns 0.
- `grep -qxF 'from substrate.record.exceptions import ProducerNotFound' tests/record/test_record_read_model.py` returns 0.
- `sh -c "! grep -qF 'from substrate.exceptions import' tests/record/test_record_integrity.py tests/record/test_record_read_model.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_integrity.py tests/record/test_record_read_model.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_integrity.py tests/record/test_record_read_model.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_integrity.py tests/record/test_record_read_model.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both tests import the record exceptions from their home and pass.

## notes

- Inventory instances T11 (`test_record_integrity.py:21`) and T12 (`test_record_read_model.py:24`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
