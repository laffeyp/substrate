# Sprint 352 — the append-at-rest and damage tests import the record's exceptions

```yaml
---
id: 352
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–351 leave it.

## scope

In `tests/kernel/test_append_at_rest.py` and `tests/record/test_damage_inside_a_record.py`, import the record exceptions from `substrate.record.exceptions`. The property to check: neither file imports from `substrate.exceptions`, and both pass.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_append_at_rest.py` (204 lines)
- `tests/record/test_damage_inside_a_record.py` (273 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- No test is removed or skipped. The docstring of `test_append_at_rest.py` (lines 3–8) is not touched.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_append_at_rest.py`
- `tests/record/test_damage_inside_a_record.py`

### Steps

1. In `tests/kernel/test_append_at_rest.py`, change line 21.

   Old:

```python
from substrate.exceptions import BusLockedError
```

   New:

```python
from substrate.record.exceptions import BusLockedError
```

2. In `tests/record/test_damage_inside_a_record.py`, change line 13.

   Old:

```python
from substrate.exceptions import CRCMismatchError, SegmentDamagedError
```

   New:

```python
from substrate.record.exceptions import CRCMismatchError, SegmentDamagedError
```

### Content assertions

- `grep -qxF 'from substrate.record.exceptions import BusLockedError' tests/kernel/test_append_at_rest.py` returns 0.
- `grep -qxF 'from substrate.record.exceptions import CRCMismatchError, SegmentDamagedError' tests/record/test_damage_inside_a_record.py` returns 0.
- `sh -c "! grep -qF 'from substrate.exceptions import' tests/kernel/test_append_at_rest.py tests/record/test_damage_inside_a_record.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_append_at_rest.py tests/record/test_damage_inside_a_record.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_append_at_rest.py tests/record/test_damage_inside_a_record.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_append_at_rest.py tests/record/test_damage_inside_a_record.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both tests import the record exceptions from their home and pass.

## notes

- Inventory instances T5 (`test_append_at_rest.py:21`) and T6 (`test_damage_inside_a_record.py:13`). `test_damage_inside_a_record.py:25` imports `Note` from `test_append_at_rest`; this card keeps both importable.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
