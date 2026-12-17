# Sprint 054 — `record/blobstore.py` and `record/framing.py` leave `_support`

```yaml
---
id: 054
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/record/blobstore.py` and the three in `src/substrate/record/framing.py` that name `substrate._support`, so they name `substrate.exceptions`, `substrate.limits` and `substrate.encoding`. The property to check: neither file contains `_support`.

## prerequisites

- 001 (`substrate.exceptions`), 003 (`substrate.limits`), 005 (`substrate.encoding`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/blobstore.py` (90 lines)
- `src/substrate/record/framing.py` (147 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one line in `blobstore.py`, three in `framing.py`.
- No file other than the two named below changes.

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
from .._support.errors import CRCMismatchError
```

   New:

```python
from ..exceptions import CRCMismatchError
```

2. In `src/substrate/record/framing.py`, change lines 31–33. Line 33 is the first line of a six-line import; its four names (`CRCMismatchError`, `FrameTooLargeError`, `SegmentDamagedError`, `TornFrameError`) and its `)` stay.

   Old:

```python
from .._support.limits import FRAME_MAX_BYTES
from .._support.encoding import to_canonical_builtins
from .._support.errors import (
```

   New:

```python
from ..limits import FRAME_MAX_BYTES
from ..encoding import to_canonical_builtins
from ..exceptions import (
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/record/blobstore.py src/substrate/record/framing.py"` returns 0.
- `grep -c '^from ..exceptions import CRCMismatchError$' src/substrate/record/blobstore.py` prints `1`.
- `grep -c '^from ..limits import FRAME_MAX_BYTES$' src/substrate/record/framing.py` prints `1`.
- `grep -c '^from ..encoding import to_canonical_builtins$' src/substrate/record/framing.py` prints `1`.
- `grep -c '^from ..exceptions import ($' src/substrate/record/framing.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as x, substrate.encoding as e, substrate.record.blobstore as b, substrate.record.framing as f; assert b.CRCMismatchError is x.CRCMismatchError and f.TornFrameError is x.TornFrameError and f.to_canonical_builtins is e.to_canonical_builtins"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_blob_claim_check.py tests/record/test_blob_path_traversal.py tests/record/test_framing.py tests/record/test_damage_inside_a_record.py -q`

## observation contract

- No record changes by design; every frame is built and checked by the same code. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk (inventory, "Importers ... outside the chunk").
- `substrate.record.blobstore` and `substrate.record.framing` are in the bottom layer of the import contract with `substrate.exceptions`, `substrate.limits` and `substrate.encoding` (sprint 014); members of that layer may import each other.
- The docstrings of both files cite section marks. They are chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
