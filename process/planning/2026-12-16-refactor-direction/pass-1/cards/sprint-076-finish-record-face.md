# Sprint 076 — finish `record/__init__.py`

---
id: 076
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/__init__.py` opens with one sentence, imports the package's thirty-nine public names and lists them in `__all__`. The checkable property: the face passes the form checks and gives every name that code outside `record/` imports from its modules, except `replay`, whose name a module of the package bears.

## prerequisites

- 048, 061, 062, 063, 064, 065, 066, 067, 068, 069, 070, 071, 072, 073, 074, 075, 078

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"
- `src/substrate/record/__init__.py`
- the modules of `src/substrate/record/` the face names

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every module path of `record/` keeps working, `substrate.record.record_reader` and `substrate.record.replay`, which substrate-ui imports, among them
- no module of `record/` or `runtime/` names `_support` any more, so the face never meets a partly loaded `_support` module
- the one module here that leaves `record/` for another part that could come back is `read_model.py`, which imports `runtime.lifecycle_events`; that module imports only `encoding` and `event`; no cycle
- no module under `src/substrate` imports a name from the package `substrate.record` itself, only its modules, so the face gives no core module an import chain to `record.replay`

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/__init__.py`

### Edits

Lines 3–5, the end of the file, old:

```python
"""The persistence layer — the segmented run record (writer / reader / torn-tail recovery), CRC
framing, the content-addressed blob store, segment sealing, the single-writer lock, off-bus
sidecars."""
```

New:

```python
"""The run record: what writes, reads, follows, locks and replays it, and its errors."""

from .blobstore import BlobStore
from .exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    ReplayError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
)
from .framing import frame
from .inputs import check_input
from .live import LiveRecord, attach
from .locking import acquire_lock, release_lock
from .read_model import INITIAL_TRIGGER_ID, Explanation, Record, RunSpan
from .record_reader import (
    has_torn_tail,
    hot_segment,
    load_envelopes,
    read_first_envelope,
    read_last_envelope,
    read_range,
    read_record,
    recover_and_read,
    recover_open_segment,
    resolve_blob_payload,
)
from .record_writer import Always, FsyncPolicy, Interval, NoFsync, RecordWriter
from .replay import HashMismatch, ReplayLevel, ReplayResult, assert_replayable
from .sidecar import DiagnosticSidecar, WriterStatsSidecar, read_sidecar

__all__ = [
    "Always",
    "BlobStore",
    "DiagnosticSidecar",
    "Explanation",
    "FrameTooLargeError",
    "FsyncPolicy",
    "HashMismatch",
    "INITIAL_TRIGGER_ID",
    "Interval",
    "LiveRecord",
    "NoFsync",
    "Record",
    "RecordIncompleteError",
    "RecordWriter",
    "ReplayError",
    "ReplayLevel",
    "ReplayResult",
    "RunSpan",
    "SegmentDamagedError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "WriterStatsSidecar",
    "acquire_lock",
    "assert_replayable",
    "attach",
    "check_input",
    "frame",
    "has_torn_tail",
    "hot_segment",
    "load_envelopes",
    "read_first_envelope",
    "read_last_envelope",
    "read_range",
    "read_record",
    "read_sidecar",
    "recover_and_read",
    "recover_open_segment",
    "release_lock",
    "resolve_blob_payload",
]
```

### Content assertions

- `sh -c '! grep -rq --include="*.py" "_support" src/substrate/record src/substrate/runtime'` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.record as r; assert len(r.__all__) == len(set(r.__all__)) == 39 and all(hasattr(r, n) for n in r.__all__)"` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import types, substrate; from substrate.record import replay; assert isinstance(replay, types.ModuleType) and substrate.replay is replay.replay"` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.record.replay import assert_replayable; from substrate.record.record_reader import read_last_envelope"` returns 0
- `sh -c '! grep -rhE --include="*.py" "from (\.\.+|substrate\.)record import" src/substrate | grep -qvE "import locking$"'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/kernel/test_typed_topology.py tests/kernel/test_attach.py tests/kernel/test_robustness_storage_and_cooldown.py tests/record/test_framing.py tests/record/test_read_range.py tests/record/test_record_writer.py tests/record/test_replay.py tests/record/test_record_read_model.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The face meets the form, and the checks return 0.

## notes

The names are the ones `src`, `conftest.py`, `scripts`, `research` and substrate-ui import from outside `record/`; the types they take or return, `Always`, `HashMismatch`, `ReplayLevel` and `RunSpan`; and the six errors. The projections have a face of their own (card 068).

A face leaves out a name that one of its own modules bears (rule 5, checked by the structure test). So the function `replay` stays at `substrate.record.replay.replay` and at `substrate.replay`, and `substrate.record.replay` is the module, as `docs/api.md` gives it.

`fsync_dir` in `record/utils.py` is used only inside `record/`, so the face leaves it out.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
