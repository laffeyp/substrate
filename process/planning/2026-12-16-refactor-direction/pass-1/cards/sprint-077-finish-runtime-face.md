# Sprint 077 — finish `runtime/__init__.py`

---
id: 077
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/__init__.py` opens with one sentence, imports thirty-four public names of the modules the form allows it, lists them in `__all__`, and loses its `NOTE` comment. The checkable property: the face passes the form checks, and `substrate`, `substrate.bus`, `substrate.record` and `substrate.runtime` each load as the first import.

## prerequisites

- 035, 048, 069, 070, 071, 072, 073, 074, 075, 076

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"
- `src/substrate/runtime/__init__.py`
- the modules of `src/substrate/runtime/` the face names

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every module path of `runtime/` keeps working, `substrate.runtime.lifecycle_events`, which substrate-ui imports, among them
- the face imports neither `execution` nor `producer_supervisor`, which import `bus`, nor `run_start`, which imports `record.read_model`
- `bus` first: `bus/bus.py` → `record.sidecar` → `record/__init__.py` → `read_model` → `runtime.lifecycle_events` → `runtime/__init__.py`, whose modules import `record.locking`, `record.record_reader`, `record.record_writer` and `record.inputs`, none of which needs `read_model` or `bus`; no cycle
- `record` first: the same chain from `record/__init__.py` on
- `runtime` first: `external_event` → `record/__init__.py` → `read_model` → `runtime.lifecycle_events`, which imports only `encoding` and `event`; no cycle
- `substrate` first: `producer.embedded` → `record.live` → `record/__init__.py`, the chain above, and then `runtime.execution` with both faces loaded

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/__init__.py`

### Edits

Lines 3–7, the end of the file, old:

```python
"""Runtime execution: startup, producer supervision, lifecycle, cancellation, pause/resume and
finalization."""

# NOTE: Why is every init empty.... its hard to find the entry point inside most of these folders
# what common python conventions are being broken here that I just don't know?
```

New:

```python
"""The runtime: a run's lifecycle events, payloads, Trigger firing, external events and result."""

from .exceptions import RecordNotAtRestError
from .external_event import ExternalEvent, append_at_rest
from .lifecycle_events import (
    INITIAL_TRIGGER_ID,
    LIFECYCLE_STRUCT_BY_KIND,
    Fingerprint,
    InjectionApplied,
    InputBuildFailed,
    PredicateQuarantined,
    ProducerCancelled,
    ProducerCompleted,
    ProducerEmittedInvalidEvent,
    ProducerFailed,
    ProducerKindManifest,
    ProducerStarted,
    RouteManifest,
    RunFailureReason,
    RunFinalised,
    RunStarted,
    TerminationMatched,
    TopologyManifest,
    TriggerFired,
    TriggerManifest,
)
from .payload_resolution import BLOB_THRESHOLD_BYTES, Emission, Lifecycle, resolve_pending
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root
from .subscription_index import SubscriptionIndex
from .trigger_firing import Firing

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "CURRENT_RUNTIME",
    "Emission",
    "ExternalEvent",
    "Fingerprint",
    "Firing",
    "INITIAL_TRIGGER_ID",
    "InjectionApplied",
    "InputBuildFailed",
    "LIFECYCLE_STRUCT_BY_KIND",
    "Lifecycle",
    "PredicateQuarantined",
    "ProducerCancelled",
    "ProducerCompleted",
    "ProducerEmittedInvalidEvent",
    "ProducerFailed",
    "ProducerKindManifest",
    "ProducerStarted",
    "RecordNotAtRestError",
    "RouteManifest",
    "RunFailureReason",
    "RunFinalised",
    "RunPhase",
    "RunResult",
    "RunStarted",
    "RunStatus",
    "SubscriptionIndex",
    "TerminationMatched",
    "TopologyManifest",
    "TriggerFired",
    "TriggerManifest",
    "append_at_rest",
    "current_record_root",
    "resolve_pending",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.runtime as r; assert len(r.__all__) == len(set(r.__all__)) == 34 and all(hasattr(r, n) for n in r.__all__)"` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types; p = types.ModuleType('substrate'); p.__path__ = ['src/substrate']; sys.modules['substrate'] = p; import substrate.bus"` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types; p = types.ModuleType('substrate'); p.__path__ = ['src/substrate']; sys.modules['substrate'] = p; import substrate.record"` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types; p = types.ModuleType('substrate'); p.__path__ = ['src/substrate']; sys.modules['substrate'] = p; import substrate.runtime"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/kernel/test_typed_topology.py tests/kernel/test_runtime.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_vocabulary_parity.py tests/kernel/test_append_at_rest.py tests/library/test_composition.py tests/record/test_record_read_model.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The face meets the form, each of the four packages loads first, and the checks return 0.

## notes

`substrate/__init__.py` runs before any of its packages, so in a normal process all four first imports share its order. The last three content assertions leave it out with an empty stand-in, as `tests/kernel/test_typed_topology.py` does, so that `bus`, `record` and `runtime` each really load first.

`Runtime`, `BUDGET_US` and the constants of `producer_supervisor.py` stay at their module paths, and `Runtime` at `substrate.Runtime`. `producer_input`, `run_manifest`, `offload_payload`, `RunTerminator` and the names of `run_finalisation.py` are used only inside `runtime/`, so the face leaves them out. `Fingerprint`, `ProducerKindManifest`, `RouteManifest` and `TriggerManifest` are the types `TopologyManifest` holds. `INITIAL_TRIGGER_ID` is read by `record/read_model.py` and `record/projections/narration.py`.

The `NOTE` comment asks why every `__init__.py` is empty. The plan gives it to pass 1 alone (comment 19), and this card, the last of the library's faces, answers it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
