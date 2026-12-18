# Sprint 341 — `blobstore.py` and `framing.py` import the record's exceptions

```yaml
---
id: 341
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–340 leave it.

## scope

Change the exceptions import of `src/substrate/record/blobstore.py` and `src/substrate/record/framing.py` from the root module `..exceptions` to the record's own `.exceptions`. The property to check: neither file imports from `..exceptions`, and the classes they raise are the objects `substrate.record.exceptions` defines.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/blobstore.py` (90 lines)
- `src/substrate/record/framing.py` (147 lines)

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

- `src/substrate/record/blobstore.py`
- `src/substrate/record/framing.py`

### Steps

1. In `src/substrate/record/blobstore.py`, change line 20.

   Old:

```python
from ..exceptions import CRCMismatchError
```

   New:

```python
from .exceptions import CRCMismatchError
```

2. In `src/substrate/record/framing.py`, change line 33.

   Old:

```python
from ..exceptions import (
```

   New:

```python
from .exceptions import (
```

   Lines 34–38 (`CRCMismatchError,`, `FrameTooLargeError,`, `SegmentDamagedError,`, `TornFrameError,`, `)`) stay.

### Content assertions

- `sh -c "! grep -qE '^from \.\.exceptions import' src/substrate/record/blobstore.py src/substrate/record/framing.py"` returns 0.
- `grep -qxF 'from .exceptions import CRCMismatchError' src/substrate/record/blobstore.py` returns 0.
- `grep -qxF 'from .exceptions import (' src/substrate/record/framing.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/ tests/kernel/test_attach.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files import their exceptions from `record/exceptions.py`, and every command above returns 0.

## notes

- Inventory instances I1 (`blobstore.py:20`) and I2 (`framing.py:33`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
