# Sprint 073 — finish `runtime/external_event.py` and `runtime/producer_supervisor.py`

---
id: 073
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/runtime/external_event.py` and `src/substrate/runtime/producer_supervisor.py` import each name from its home and open with one sentence that is true of the whole module. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 002, 008, 012, 019, 031, 035, 037, 038

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors", "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/producer_supervisor.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes
- `external_event.py` takes `RegistrationError` from `exceptions.py`, so it no longer imports `topology/`
- `substrate.runtime.external_event` still gives `RecordNotAtRestError`
- `payload_resolution.py` does not import `external_event.py`, and `bus/bus.py` does not import `producer_supervisor.py`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/producer_supervisor.py`

### Edits

`src/substrate/runtime/external_event.py`, line 3, old:

```python
"""An application event appended to a record at rest."""
```

New:

```python
"""An application event from outside the run: injected, given on resume, or appended at rest."""
```

`src/substrate/runtime/external_event.py`, lines 14–30 as card 037 leaves them, old:

```python
from .._support.limits import BLOB_THRESHOLD_BYTES
from ..event import build_envelope
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
)
from .._support.encoding import SafeCanonical, try_canonical
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from ..topology.registration import RegistrationError
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
```

New:

```python
from ..encoding import SafeCanonical, try_canonical
from ..event import build_envelope
from ..event.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
)
from ..exceptions import RegistrationError
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
from .payload_resolution import BLOB_THRESHOLD_BYTES
```

`src/substrate/runtime/producer_supervisor.py`, lines 3–20, old:

```python
"""The ProducerSupervisor: the Producer tasks, their budgets, and cancellation.

Extracted from the Runtime (refactor stage 4). The supervisor owns the live
Producer tasks (`tasks`, `task_by_instance`), the maps that name each instance's kind and
parent (`kind_by_instance`, `parent_by_instance`), the cancel-reason annotations
(`cancel_reasons`), the per-instance began set, and the per-producer wall-clock and
event-count budget enforcement. It exposes `live_instances()` — the instance -> kind map
the session registry and the interrupt tests read to find a live model or tool — so no
caller outside the runtime reaches into the run's private state for it.

This is a behaviour-preserving extraction (Extract Class + Hide Delegate): every recorded
frame is byte-identical to the Runtime-owned version — the ProducerStarted/Completed
frames, the ProducerFailed budget block, and the ProducerCancelled cause are unchanged, and
budget enforcement and cancellation ordering are unchanged. Only the HOME of the supervision
state and jobs changed. The Runtime constructs one supervisor per run, wires it to the Bus,
and delegates to it; the Bus submits a Producer's emissions through `submit_emission` and
starts scheduled Producers through the supervisor's `flush_scheduled`.
"""
```

New:

```python
"""The ProducerSupervisor: the Producer tasks of a run, their budgets, and their cancellation."""
```

`src/substrate/runtime/producer_supervisor.py`, lines 27–40 as card 038 leaves them, old:

```python
from .._support.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    TERMINATION_MATCHED,
)
from .._support.errors import describe_error
from ..event import Event
from ..bus import Bus
from .exceptions import _EventCapExceededError
from .payload_resolution import Lifecycle
from ..termination.policy import Decision
from ..topology.registration import Registration
```

New:

```python
from ..bus import Bus
from ..event import Event
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    TERMINATION_MATCHED,
)
from ..termination.policy import Decision
from ..topology.registration import Registration
from ..utils import describe_error
from .exceptions import _EventCapExceededError
from .payload_resolution import Lifecycle
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/runtime/external_event.py src/substrate/runtime/producer_supervisor.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/external_event.py src/substrate/runtime/producer_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/external_event.py src/substrate/runtime/producer_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/external_event.py src/substrate/runtime/producer_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/external_event.py src/substrate/runtime/producer_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/external_event.py or runtime/producer_supervisor.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_external_event.py tests/kernel/test_append_at_rest.py tests/kernel/test_inject_event.py tests/kernel/test_budget.py tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_producer.py tests/kernel/test_cancel_before_start.py tests/kernel/test_cancel_others.py tests/kernel/test_producer_timeout_error.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

The old docstring of `external_event.py` names one of the three ways an event enters; `ExternalEvent.entry` holds `resume`, `inject` and `at_rest`. The `# NOTE:` comment above `class ExternalEvent` stays: the plan gives it to passes 3 and 6 (comment 11).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
