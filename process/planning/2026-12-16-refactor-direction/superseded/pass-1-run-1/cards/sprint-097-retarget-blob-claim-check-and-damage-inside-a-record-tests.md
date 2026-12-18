# Sprint 097 — `tests/record/test_blob_claim_check.py` and `tests/record/test_damage_inside_a_record.py` import from the new places

```yaml
---
id: 097
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the five imports in `tests/record/test_blob_claim_check.py` that name `substrate.view.standard`, `substrate._support.limits`, `substrate.producer.definition`, `substrate.view.definition` or `substrate._support.names`, and the one in `tests/record/test_damage_inside_a_record.py` that names `substrate._support.errors`, so each names the module that holds the thing when pass 1 ends: `substrate.view`, `substrate.limits`, `substrate.producer`, `substrate.names`, `substrate.exceptions`. The property to check: neither file contains `substrate._support`, `producer.definition`, `view.definition` or `view.standard`, and both still collect and pass the same 28 tests.

## prerequisites

- 001 (`CRCMismatchError`, `SegmentDamagedError` in `substrate.exceptions`), 003 (`BLOB_THRESHOLD_BYTES` in `substrate.limits`), 004 (`ViewName` in `substrate.names`)
- 046 (`View`), 047 (`PerKindLatest` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- 074, 076 (`tests/support/pause_resume.py` and `tests/kernel/test_append_at_rest.py`, which `test_damage_inside_a_record.py` imports, are already retargeted; this card needs nothing from them)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_blob_claim_check.py` (141 lines)
- `tests/record/test_damage_inside_a_record.py` (275 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (141 and 275).
- No test is removed, skipped or renamed: `test_blob_claim_check.py` keeps its three test functions, `test_damage_inside_a_record.py` its fifteen (five of them parametrized).
- In `test_damage_inside_a_record.py`, line 16, `from substrate.runtime.external_event import append_at_rest`, stays: `append_at_rest` is defined there ("Chunk 1c corrections", 4). Lines 14 and 17–28 stay.
- In `test_blob_claim_check.py`, lines 14–18, 21–22 and the function-local imports at lines 131–132 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_blob_claim_check.py`
- `tests/record/test_damage_inside_a_record.py`

### Steps

1. In `tests/record/test_blob_claim_check.py`, change lines 19–20.

   Old:

```python
from substrate.view.standard import PerKindLatest
from substrate._support.limits import BLOB_THRESHOLD_BYTES
```

   New:

```python
from substrate.view import PerKindLatest
from substrate.limits import BLOB_THRESHOLD_BYTES
```

2. In the same file, change lines 23–25.

   Old:

```python
from substrate.producer.definition import Producer
from substrate.view.definition import View
from substrate._support.names import ViewName
```

   New:

```python
from substrate.producer import Producer
from substrate.view import View
from substrate.names import ViewName
```

3. In `tests/record/test_damage_inside_a_record.py`, change line 15.

   Old:

```python
from substrate._support.errors import CRCMismatchError, SegmentDamagedError
```

   New:

```python
from substrate.exceptions import CRCMismatchError, SegmentDamagedError
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition|view\.definition|view\.standard' tests/record/test_blob_claim_check.py tests/record/test_damage_inside_a_record.py"` returns 0.
- `grep -c '^from substrate.view import PerKindLatest$' tests/record/test_blob_claim_check.py` prints `1`.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/record/test_blob_claim_check.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_blob_claim_check.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/record/test_blob_claim_check.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' tests/record/test_blob_claim_check.py` prints `1`.
- `grep -c '^from substrate.exceptions import CRCMismatchError, SegmentDamagedError$' tests/record/test_damage_inside_a_record.py` prints `1`.
- `test "$(wc -l < tests/record/test_blob_claim_check.py)" -eq 141 && test "$(wc -l < tests/record/test_damage_inside_a_record.py)" -eq 275` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_blob_claim_check.py` prints `3`; the same for `tests/record/test_damage_inside_a_record.py` prints `15`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_blob_claim_check.py tests/record/test_damage_inside_a_record.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_blob_claim_check.py tests/record/test_damage_inside_a_record.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_blob_claim_check.py tests/record/test_damage_inside_a_record.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_blob_claim_check.py tests/record/test_damage_inside_a_record.py -q` reports `28 passed`: three, and 25 cases from fifteen functions.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or an inner module of `producer/` or `view/`, both pass their 28 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_blob_claim_check.py` keeps two separate `from substrate.view import ...` lines (19 and 24), one statement per changed line ("Chunk 1c corrections", 6).
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
