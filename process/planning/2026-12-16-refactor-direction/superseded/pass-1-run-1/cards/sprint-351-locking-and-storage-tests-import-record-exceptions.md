# Sprint 351 — the locking and storage tests import the record's exceptions

```yaml
---
id: 351
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–350 leave it.

## scope

In `tests/kernel/test_locking.py` and `tests/kernel/test_robustness_storage_and_cooldown.py`, import `BusLockedError` from `substrate.record.exceptions`. The property to check: neither file imports from `substrate.exceptions`, and both pass.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_locking.py` (25 lines)
- `tests/kernel/test_robustness_storage_and_cooldown.py` (83 lines)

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

- `tests/kernel/test_locking.py`
- `tests/kernel/test_robustness_storage_and_cooldown.py`

### Steps

1. Change line 7 of each file. The line is the same in both.

   Old:

```python
from substrate.exceptions import BusLockedError
```

   New:

```python
from substrate.record.exceptions import BusLockedError
```

### Content assertions

- `grep -qxF 'from substrate.record.exceptions import BusLockedError' tests/kernel/test_locking.py` returns 0.
- `grep -qxF 'from substrate.record.exceptions import BusLockedError' tests/kernel/test_robustness_storage_and_cooldown.py` returns 0.
- `sh -c "! grep -qF 'from substrate.exceptions import' tests/kernel/test_locking.py tests/kernel/test_robustness_storage_and_cooldown.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_locking.py tests/kernel/test_robustness_storage_and_cooldown.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_locking.py tests/kernel/test_robustness_storage_and_cooldown.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_locking.py tests/kernel/test_robustness_storage_and_cooldown.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both tests import `BusLockedError` from its home and pass.

## notes

- Inventory instances T3 (`test_locking.py:7`) and T4 (`test_robustness_storage_and_cooldown.py:7`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
