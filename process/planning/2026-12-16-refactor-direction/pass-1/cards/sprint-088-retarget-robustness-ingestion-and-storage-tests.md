# Sprint 088 — `tests/kernel/test_robustness_ingestion.py` and `tests/kernel/test_robustness_storage_and_cooldown.py` import from the new places

```yaml
---
id: 088
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `tests/kernel/test_robustness_ingestion.py` that name `substrate._support.limits` or `substrate._support.encoding`, and the two in `tests/kernel/test_robustness_storage_and_cooldown.py` that name `substrate._support.limits` or `substrate._support.errors`, so each names the module that holds the thing when pass 1 ends: `substrate.limits`, `substrate.encoding`, `substrate.exceptions`. The property to check: neither file contains `substrate._support`, and both still collect and pass the same fifteen tests.

## prerequisites

- 001 (`BusLockedError` in `substrate.exceptions`), 003 (`BLOB_THRESHOLD_BYTES` in `substrate.limits`), 005 (`safe_raw`, `try_canonical` in `substrate.encoding`)
- 075 (`tests/kernel/robustness_topologies.py`, which both files import, already takes the parts from the packages; this card needs nothing from it)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_robustness_ingestion.py` (96 lines)
- `tests/kernel/test_robustness_storage_and_cooldown.py` (83 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (96 and 83).
- No test is removed, skipped or renamed: `test_robustness_ingestion.py` keeps its nine test functions, `test_robustness_storage_and_cooldown.py` its six.
- In `test_robustness_ingestion.py`, lines 12–21 stay. In `test_robustness_storage_and_cooldown.py`, lines 8–16 and the function-local `from substrate.record import locking` (line 23) stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_robustness_ingestion.py`
- `tests/kernel/test_robustness_storage_and_cooldown.py`

### Steps

1. In `tests/kernel/test_robustness_ingestion.py`, change lines 10–11.

   Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.encoding import safe_raw, try_canonical
```

   New:

```python
from substrate.limits import BLOB_THRESHOLD_BYTES
from substrate.encoding import safe_raw, try_canonical
```

2. In `tests/kernel/test_robustness_storage_and_cooldown.py`, change lines 6–7.

   Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.errors import BusLockedError
```

   New:

```python
from substrate.limits import BLOB_THRESHOLD_BYTES
from substrate.exceptions import BusLockedError
```

### Content assertions

- `sh -c "! grep -q 'substrate\._support' tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py"` returns 0.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/kernel/test_robustness_ingestion.py` prints `1`.
- `grep -c '^from substrate.encoding import safe_raw, try_canonical$' tests/kernel/test_robustness_ingestion.py` prints `1`.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/kernel/test_robustness_storage_and_cooldown.py` prints `1`.
- `grep -c '^from substrate.exceptions import BusLockedError$' tests/kernel/test_robustness_storage_and_cooldown.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_robustness_ingestion.py)" -eq 96 && test "$(wc -l < tests/kernel/test_robustness_storage_and_cooldown.py)" -eq 83` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_robustness_ingestion.py` prints `9`; the same for `tests/kernel/test_robustness_storage_and_cooldown.py` prints `6`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py -q` reports `15 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support`, both pass their fifteen tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- The content assertion searches for `substrate\._support`, not `_support`, as cards 078 and 081 do ("Chunk 1c corrections", 5).
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
