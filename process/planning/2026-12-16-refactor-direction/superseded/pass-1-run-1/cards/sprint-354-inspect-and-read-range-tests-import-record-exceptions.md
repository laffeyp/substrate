# Sprint 354 — the inspect and read-range tests import the record's exceptions

```yaml
---
id: 354
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–353 leave it.

## scope

In `tests/record/test_inspect.py` and `tests/record/test_read_range.py`, import the record exceptions from `substrate.record.exceptions`. The property to check: neither file imports from `substrate.exceptions`, and both pass.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_inspect.py` (317 lines)
- `tests/record/test_read_range.py` (106 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- No test is removed or skipped. The docstring of `test_read_range.py` (line 3) is not touched.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_inspect.py`
- `tests/record/test_read_range.py`

### Steps

1. In `tests/record/test_inspect.py`, change line 20.

   Old:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

   New:

```python
from substrate.record.exceptions import ProducerNotFound, SequenceOutOfRange
```

2. In `tests/record/test_read_range.py`, change line 13.

   Old:

```python
from substrate.exceptions import RecordGapError
```

   New:

```python
from substrate.record.exceptions import RecordGapError
```

### Content assertions

- `grep -qxF 'from substrate.record.exceptions import ProducerNotFound, SequenceOutOfRange' tests/record/test_inspect.py` returns 0.
- `grep -qxF 'from substrate.record.exceptions import RecordGapError' tests/record/test_read_range.py` returns 0.
- `sh -c "! grep -qF 'from substrate.exceptions import' tests/record/test_inspect.py tests/record/test_read_range.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_inspect.py tests/record/test_read_range.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_inspect.py tests/record/test_read_range.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_inspect.py tests/record/test_read_range.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both tests import the record exceptions from their home and pass.

## notes

- Inventory instances T9 (`test_inspect.py:20`) and T10 (`test_read_range.py:13`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
