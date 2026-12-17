# Sprint 151 — the blob-claim-check and record-read-model tests take `ViewName` from `substrate.view`

```yaml
---
id: 151
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `tests/` is that of `2f3fb7fc`, as card 097 leaves `tests/record/test_blob_claim_check.py` and card 102 leaves `tests/record/test_record_read_model.py`.

## scope

Change the one import of `ViewName` in `tests/record/test_blob_claim_check.py` and in `tests/record/test_record_read_model.py` from `substrate.names` to `substrate.view`. This is the last importer of `ViewName` from `substrate.names`. The property to check: neither file imports `ViewName` from `names`, both still collect and pass the same tests, and no file under `src`, `tests`, `research` or `scripts` imports `ViewName` from `names` except `src/substrate/view.py`.

## prerequisites

- 097 (`test_blob_claim_check.py` reads `from substrate.names import ViewName` at line 25)
- 102 (`test_record_read_model.py` reads `from substrate.names import ViewName` at line 29)
- 142 (`substrate.view` exports `ViewName`)
- 143–150 (the other importers have moved; the `git grep` assertion below needs them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_blob_claim_check.py` (141 lines)
- `tests/record/test_record_read_model.py` (181 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (141 and 181).
- No test is removed, skipped or renamed: `test_blob_claim_check.py` keeps its three test functions, `test_record_read_model.py` its six.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_blob_claim_check.py`
- `tests/record/test_record_read_model.py`

### Steps

1. In `tests/record/test_blob_claim_check.py`, change line 25, the last module-level import line. Line 24, `from substrate.view import View`, stays.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

2. In `tests/record/test_record_read_model.py`, change line 29 with the same old and new line. Line 28, `from substrate.view import View`, and line 30 stay.

3. `uv run --locked --extra dev --python 3.12 ruff format tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py`.

### Content assertions

- `grep -c '^from substrate.view import ViewName$' tests/record/test_blob_claim_check.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' tests/record/test_record_read_model.py` prints `1`.
- `sh -c "! git grep -nE 'names import (ViewName|.*[ ,]ViewName)' -- src tests research scripts ':!src/substrate/view.py'"` returns 0 (the last importer from `names` has moved).
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, tests.record.test_blob_claim_check as b, tests.record.test_record_read_model as m; assert b.ViewName is v.ViewName and m.ViewName is v.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py -q`

No `mypy` command: neither file is under `src/substrate` (deck, "Edited under direction 25").

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both test files import `ViewName` from the View module, nothing but `view.py` imports it from `names`, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152). The `git grep` assertion holds only when 142–150 have run; it is the precondition card 152 relies on.
- Cards 097 and 102 change import lines one for one, so the line numbers above are those at `2f3fb7fc`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
