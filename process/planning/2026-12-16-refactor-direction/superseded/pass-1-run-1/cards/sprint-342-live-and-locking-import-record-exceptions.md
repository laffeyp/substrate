# Sprint 342 — `live.py` and `locking.py` import the record's exceptions

```yaml
---
id: 342
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–341 leave it.

## scope

Change the exceptions import of `src/substrate/record/live.py` and `src/substrate/record/locking.py` from `..exceptions` to the record's own `.exceptions`. The property to check: neither file imports from `..exceptions`.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/live.py` (137 lines)
- `src/substrate/record/locking.py` (70 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the one import line in each file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/live.py`
- `src/substrate/record/locking.py`

### Steps

1. In `src/substrate/record/live.py`, change line 36.

   Old:

```python
from ..exceptions import SegmentDamagedError
```

   New:

```python
from .exceptions import SegmentDamagedError
```

2. In `src/substrate/record/locking.py`, change line 21.

   Old:

```python
from ..exceptions import BusLockedError, UnsupportedPlatformError
```

   New:

```python
from .exceptions import BusLockedError, UnsupportedPlatformError
```

### Content assertions

- `sh -c "! grep -qE '^from \.\.exceptions import' src/substrate/record/live.py src/substrate/record/locking.py"` returns 0.
- `grep -qxF 'from .exceptions import SegmentDamagedError' src/substrate/record/live.py` returns 0.
- `grep -qxF 'from .exceptions import BusLockedError, UnsupportedPlatformError' src/substrate/record/locking.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/live.py src/substrate/record/locking.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/live.py src/substrate/record/locking.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/live.py src/substrate/record/locking.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_damage_inside_a_record.py tests/record/test_blob_claim_check.py tests/kernel/test_attach.py tests/kernel/test_record_runs.py tests/kernel/test_locking.py tests/kernel/test_robustness_storage_and_cooldown.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files import their exceptions from `record/exceptions.py`, and every command above returns 0.

## notes

- Inventory instances I3 (`live.py:36`) and I4 (`locking.py:21`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
