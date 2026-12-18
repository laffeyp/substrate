# Sprint 362 — `record/__init__.py` states the run record's public parts

```yaml
---
id: 362
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (package statement). Written against substrate `fbddbee4` as cards 339–361 leave it.

## scope

Replace the docstring-only `src/substrate/record/__init__.py` with a file that opens with one plain sentence, imports the 27 names the package root publishes from the record's own modules (`projections/` excepted), and lists them in `__all__`. The property to check: the file has an `import` and an `__all__`, and each name in `substrate.record.__all__` is the object `substrate` publishes under that name.

## prerequisites

- 358, 361

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/__init__.py` (5 lines)
- `src/substrate/__init__.py` lines 17–97 (the names the root takes from `record`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/record/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- No module under `src/substrate/record/` other than `__init__.py` changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/__init__.py`

### Steps

1. Replace the whole of `src/substrate/record/__init__.py` so that it reads exactly:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run record: writing, reading, following and replaying it, and its exceptions."""

from .blobstore import BlobStore
from .exceptions import (
    BusLockedError,
    CRCMismatchError,
    FrameTooLargeError,
    FsyncError,
    ProducerNotFound,
    RecordGapError,
    RecordIncompleteError,
    ReplayError,
    SegmentDamagedError,
    SequenceOutOfRange,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedPlatformError,
)
from .live import LiveRecord, attach
from .read_model import Explanation, Record
from .record_reader import (
    has_torn_tail,
    read_first_envelope,
    read_last_envelope,
    read_range,
    read_record,
    resolve_blob_payload,
)
from .replay import ReplayResult, assert_replayable, replay

__all__ = [
    "BlobStore",
    "LiveRecord",
    "attach",
    "Record",
    "Explanation",
    "has_torn_tail",
    "read_first_envelope",
    "read_last_envelope",
    "read_range",
    "read_record",
    "resolve_blob_payload",
    "replay",
    "assert_replayable",
    "ReplayResult",
    "BusLockedError",
    "CRCMismatchError",
    "FrameTooLargeError",
    "FsyncError",
    "ProducerNotFound",
    "RecordGapError",
    "RecordIncompleteError",
    "ReplayError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
]
```

2. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/record/__init__.py`.

### Content assertions

- `grep -qE '^from \.' src/substrate/record/__init__.py` returns 0.
- `grep -qxF '__all__ = [' src/substrate/record/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.record as r; assert len(r.__all__) == 27 == len(set(r.__all__)); assert all(getattr(r, n) is getattr(substrate, n) for n in r.__all__)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.bus, substrate.record.sidecar, substrate.runtime.execution, substrate.embedded"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/__init__.py`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/ tests/kernel/test_attach.py tests/kernel/test_runtime.py tests/test_public_api.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

`record/__init__.py` states the record's 27 public names, and every command above returns 0.

## notes

- Inventory instances Z1 (header- and docstring-only `__init__.py`, direction 6) and D1 (its docstring cites no marker but is a three-line list; the new one is one sentence).
- Eager imports, not the lazy form of `runtime/__init__.py`: deck Settled R4 traces why no import cycle arises (`substrate.bus` imports `record.sidecar` first; none of the record modules imports `bus`, `runtime.execution` or `embedded`). The second content assertion imports the three modules that reach `record` during `import substrate`.
- Which names: deck Settled R3.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
