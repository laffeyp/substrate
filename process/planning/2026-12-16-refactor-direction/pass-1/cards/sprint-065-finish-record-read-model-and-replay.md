# Sprint 065 — finish `record/read_model.py` and `record/replay.py`

---
id: 065
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/read_model.py` and `src/substrate/record/replay.py` import each name from its home and open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 004, 005, 006, 008, 012, 014, 020

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors", "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/record/read_model.py`
- `src/substrate/record/replay.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes
- `runtime/lifecycle_events.py` imports only `encoding` and `event`, and `runtime/__init__.py` holds only a docstring until card 077, so `read_model` → `runtime.lifecycle_events` ends there; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/read_model.py`
- `src/substrate/record/replay.py`

### Edits

`src/substrate/record/read_model.py`, lines 3–23, old:

```python
"""`Record`, the read model over a run's log (stage 10, design r4 "Reading the record").

The log is the write model. `Record.open(path)` reads and CRC-checks the frames ONCE and keeps
them, so several questions about one record cost one read (today every `projections/` function
calls `load_envelopes` first, so a provenance question and a graph question read the file twice).
It owns four things: the cached frames, the index of firings, the run's `TopologyManifest`, and
the blob resolver.

Two views of the same cached frames:

- `events()` yields one `types.Event` per frame, in seq order. A lifecycle frame's payload is the
  typed Struct from `lifecycle.py` (`TriggerFired`, `ProducerStarted`, ...); an application frame's
  payload stays the decoded JSON value. A blob-stub payload is redeemed by default, lazily, as the
  iterator reaches the frame.
- `events_raw()` yields the frame dicts exactly as written (blob stubs left in place), for the
  integrity readers (torn-tail, blob-integrity, byte comparison). The dicts are the cache itself,
  so a caller must not mutate them.

`read_record` and `load_envelopes` are unchanged and keep their `resolve_blobs` flag for external
callers; `Record` is the read surface the projections move onto, one at a time.
"""
```

New:

```python
"""`Record`, which reads a run record once and gives its frames as dicts or typed Events."""
```

`src/substrate/record/read_model.py`, lines 35–47 of the file before this card, old:

```python
from .._support.limits import INITIAL_TRIGGER_ID
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from .._support.errors import ProducerNotFound, RecordIncompleteError, UnsupportedFrameVersion
from ..runtime.lifecycle_events import LIFECYCLE_STRUCT_BY_KIND, ProducerStarted, TriggerFired
from ..runtime.lifecycle_events import TopologyManifest
from ..event import Event, ProducerRef
from .record_reader import _read_record_raw, resolve_blob_payload
```

New:

```python
from ..event import Event, ProducerRef
from ..event.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from ..exceptions import ProducerNotFound
from ..runtime.lifecycle_events import (
    INITIAL_TRIGGER_ID,
    LIFECYCLE_STRUCT_BY_KIND,
    ProducerStarted,
    TopologyManifest,
    TriggerFired,
)
from .exceptions import RecordIncompleteError, UnsupportedFrameVersion
from .record_reader import _read_record_raw, resolve_blob_payload
```

`src/substrate/record/replay.py`, lines 3–26, old:

```python
"""The replay engine — honest tiers of reconstruction from a record (technical §12).

Levels (the honesty ladder — a record admits exactly the tiers its content supports):

- **Level 1 — state reconstruction.** Read frames in seq order, count kinds, expose the
  event stream. Any View's state at any seq is reconstructable (see inspect.view_at);
  this level establishes the stream + counts the higher levels build on.
- **Level 2 — decision reconstruction.** Level 1 plus verification of the recorded
  runtime decisions: every substrate.TriggerFired carried its resolved input AND an
  input_sha256, and Level 2 RE-COMPUTES the canonical hash of the recorded resolved
  input and checks it matches input_sha256 (D-5). No re-execution — the decisions were
  recorded when they happened; replay reads and verifies them.
- **Level 3(a) — native re-execution (precondition check only here).** Re-run the
  topology with real Producers. Preconditioned, verified from RunStarted: every Producer
  kind author-flagged deterministic AND replay_ceiling == "3a". The runtime checks and
  REFUSES rather than producing a divergence. This module performs the precondition check
  (the gate); actually re-running the topology is the Runtime's job, driven by the CLI.
- **Level 3(b) — substitution re-execution.** DEFERRED (see BLACKBOARD ## Deferred): it
  needs a t-replay decision (deterministic clock substitution) not yet specified. Not
  faked here — replay(level="3b") raises NotImplementedError with the reason.

Inputs accept a record root path (so the blob store and manifest are reachable) or an
iterable of envelope dicts (Level 1/2 only — no blob resolution, no manifest).
"""
```

New:

```python
"""Checks a run record at replay levels 1, 2 and 3a, and refuses level 3b."""
```

`src/substrate/record/replay.py`, lines 37–43 as card 006 leaves them, old:

```python
from .._support.kinds import RUN_FINALISED, RUN_STARTED, TRIGGER_FIRED
from .._support.encoding import content_hash, sha256_hex
from .._support.errors import CRCMismatchError, RecordIncompleteError
from .blobstore import BlobStore
from .exceptions import ReplayError as ReplayError
from .read_model import Record
from ..event import BlobRef
```

New:

```python
from ..encoding import content_hash, sha256_hex
from ..event import BlobRef
from ..event.kinds import RUN_FINALISED, RUN_STARTED, TRIGGER_FIRED
from ..exceptions import CRCMismatchError
from .blobstore import BlobStore
from .exceptions import RecordIncompleteError, ReplayError as ReplayError
from .read_model import Record
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/record/read_model.py src/substrate/record/replay.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/read_model.py src/substrate/record/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/read_model.py src/substrate/record/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/read_model.py src/substrate/record/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/read_model.py src/substrate/record/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/read_model.py or record/replay.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_read_model.py tests/record/test_replay.py tests/record/test_record_sources_agree.py tests/record/test_runs_on_a_record.py tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py tests/record/test_blob_claim_check.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

substrate-ui imports `assert_replayable` from `substrate.record.replay`; the path and the name stay. The message of `NotImplementedError` in `replay` names an amendment; it is a string the program raises, not a docstring, and it stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
