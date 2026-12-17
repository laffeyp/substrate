# Sprint 057 — `record/record_reader.py` and `record/record_writer.py` leave `_support`

```yaml
---
id: 057
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/record/record_reader.py` and the two in `src/substrate/record/record_writer.py` that name `substrate._support`, so they name `substrate.exceptions` and `substrate.limits`. The property to check: neither file contains `_support`.

## prerequisites

- 001 (`substrate.exceptions`), 003 (`substrate.limits`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/record_reader.py` (330 lines)
- `src/substrate/record/record_writer.py` (206 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one line in `record_reader.py`, two in `record_writer.py`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_reader.py`
- `src/substrate/record/record_writer.py`

### Steps

1. In `src/substrate/record/record_reader.py`, change line 18.

   Old:

```python
from .._support.errors import CRCMismatchError, RecordGapError, TornFrameError
```

   New:

```python
from ..exceptions import CRCMismatchError, RecordGapError, TornFrameError
```

2. In `src/substrate/record/record_writer.py`, change lines 34–35.

   Old:

```python
from .._support.limits import SEGMENT_MAX_BYTES
from .._support.errors import FsyncError
```

   New:

```python
from ..limits import SEGMENT_MAX_BYTES
from ..exceptions import FsyncError
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/record/record_reader.py src/substrate/record/record_writer.py"` returns 0.
- `grep -c '^from ..exceptions import CRCMismatchError, RecordGapError, TornFrameError$' src/substrate/record/record_reader.py` prints `1`.
- `grep -c '^from ..limits import SEGMENT_MAX_BYTES$' src/substrate/record/record_writer.py` prints `1`.
- `grep -c '^from ..exceptions import FsyncError$' src/substrate/record/record_writer.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as x, substrate.limits as m, substrate.record.record_reader as r, substrate.record.record_writer as w; assert r.RecordGapError is x.RecordGapError and w.FsyncError is x.FsyncError and w.SEGMENT_MAX_BYTES == m.SEGMENT_MAX_BYTES"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_reader.py src/substrate/record/record_writer.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_reader.py src/substrate/record/record_writer.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/record_reader.py src/substrate/record/record_writer.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py tests/record/test_read_range.py tests/record/test_record_writer.py tests/record/test_record_integrity.py -q`

## observation contract

- No record changes by design; the writer appends the same frames and the reader checks them the same way. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `substrate.record.record_reader` and `substrate.record.record_writer` are in the bottom layer of the import contract with `substrate.exceptions` and `substrate.limits`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
