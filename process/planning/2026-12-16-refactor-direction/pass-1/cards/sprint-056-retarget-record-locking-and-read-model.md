# Sprint 056 — `record/locking.py` and `record/read_model.py` leave `_support`

```yaml
---
id: 056
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/record/locking.py` and the three in `src/substrate/record/read_model.py` that name `substrate._support`, so they name `substrate.exceptions`, `substrate.limits` and `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 001 (`substrate.exceptions`), 002 (the kind vocabulary in `substrate.event`), 003 (`substrate.limits`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/locking.py` (70 lines)
- `src/substrate/record/read_model.py` (223 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one line in `locking.py`, three in `read_model.py`.
- In `read_model.py`, line 46, `from ..event import Event, ProducerRef`, stays as its own statement.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/locking.py`
- `src/substrate/record/read_model.py`

### Steps

1. In `src/substrate/record/locking.py`, change line 21.

   Old:

```python
from .._support.errors import BusLockedError, UnsupportedPlatformError
```

   New:

```python
from ..exceptions import BusLockedError, UnsupportedPlatformError
```

2. In `src/substrate/record/read_model.py`, change lines 35, 36 and 43. Line 36 is the first line of a seven-line import; its five names (`LIFECYCLE_SCHEMA_VERSION`, `PRODUCER_STARTED`, `RUN_FINALISED`, `RUN_STARTED`, `TRIGGER_FIRED`) and its `)` on line 42 stay.

   Old lines 35–36, new lines 35–36:

```python
from .._support.limits import INITIAL_TRIGGER_ID
from .._support.kinds import (
```
```python
from ..limits import INITIAL_TRIGGER_ID
from ..event import (
```

   Old line 43, new line 43:

```python
from .._support.errors import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion
```
```python
from ..exceptions import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/record/locking.py src/substrate/record/read_model.py"` returns 0.
- `grep -c '^from ..exceptions import BusLockedError, UnsupportedPlatformError$' src/substrate/record/locking.py` prints `1`.
- `grep -c '^from ..limits import INITIAL_TRIGGER_ID$' src/substrate/record/read_model.py` prints `1`.
- `grep -c '^from ..event import' src/substrate/record/read_model.py` prints `2`.
- `grep -c '^from ..exceptions import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion$' src/substrate/record/read_model.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as x, substrate.limits as m, substrate.record.locking as l, substrate.record.read_model as r; assert l.BusLockedError is x.BusLockedError and r.UnsupportedFrameVersion is x.UnsupportedFrameVersion and r.INITIAL_TRIGGER_ID is m.INITIAL_TRIGGER_ID"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_locking.py tests/record/test_record_read_model.py tests/record/test_unsupported_frame_version.py tests/record/test_topology_manifest.py tests/record/test_runs_on_a_record.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; the comparison reads every record through `Record`.

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `read_model.py` then has two imports from `..event`: the kinds at line 36 and `Event`, `ProducerRef` at line 46. They are left as two statements so that each change is one line.
- `substrate.record.locking` and `substrate.record.read_model` are in the bottom layer of the import contract with the three modules they now import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
