# Sprint 344 — `record_writer.py` and `replay.py` import the record's exceptions

```yaml
---
id: 344
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–343 leave it.

## scope

Change the record-exception imports of `src/substrate/record/record_writer.py` and `src/substrate/record/replay.py` from `..exceptions` to the record's own `.exceptions`. The property to check: neither file imports from `..exceptions`.

## prerequisites

- 339, 340

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/record_writer.py` (206 lines)
- `src/substrate/record/replay.py` (as card 340 leaves it, 236 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the one import line in each file changes; `replay.py` line 40, `from .exceptions import ReplayError as ReplayError`, stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_writer.py`
- `src/substrate/record/replay.py`

### Steps

1. In `src/substrate/record/record_writer.py`, change line 35.

   Old:

```python
from ..exceptions import FsyncError
```

   New:

```python
from .exceptions import FsyncError
```

2. In `src/substrate/record/replay.py`, change line 39 (as card 340 left it).

   Old:

```python
from ..exceptions import CRCMismatchError, RecordIncompleteError
```

   New:

```python
from .exceptions import CRCMismatchError, RecordIncompleteError
```

### Content assertions

- `sh -c "! grep -qE '^from \.\.exceptions import' src/substrate/record/record_writer.py src/substrate/record/replay.py"` returns 0.
- `grep -qxF 'from .exceptions import FsyncError' src/substrate/record/record_writer.py` returns 0.
- `grep -qxF 'from .exceptions import CRCMismatchError, RecordIncompleteError' src/substrate/record/replay.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_writer.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_writer.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/record_writer.py src/substrate/record/replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/ tests/kernel/test_attach.py tests/kernel/test_error_hierarchy.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files import their exceptions from `record/exceptions.py`, and every command above returns 0.

## notes

- Inventory instances I7 (`record_writer.py:35`) and I8 (`replay.py:39`; at `fbddbee4` the line also imported `SubstrateError`, which card 340 dropped with the class).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
