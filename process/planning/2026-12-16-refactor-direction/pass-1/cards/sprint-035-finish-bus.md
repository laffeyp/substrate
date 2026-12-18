# Sprint 035 — finish `bus/bus.py` and `bus/__init__.py`

---
id: 035
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/bus/bus.py` imports each name from its home and opens with one sentence, and `src/substrate/bus/__init__.py` also exports the package's own error, `ReentrantAppendError`. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 010, 014, 019, 029, 034

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/bus/bus.py`
- `src/substrate/bus/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes, so every frame the Bus appends is unchanged
- no module the Bus imports at run time imports `substrate.bus`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/bus/bus.py`
- `src/substrate/bus/__init__.py`

### Edits

`src/substrate/bus/__init__.py`, lines 5–7 as card 033 leaves them, old:

```python
from .bus import Bus

__all__ = ["Bus"]
```

New:

```python
from .bus import Bus
from .exceptions import ReentrantAppendError

__all__ = ["Bus", "ReentrantAppendError"]
```

`src/substrate/bus/bus.py`, lines 3–28, old:

```python
"""The Bus — the specification's central object (technical §6.1, §6.2, §8).

The Bus is the single writer. It owns admission (the credit-gated inbox the Producer
tasks submit to), the submission path, the writer loop that drives the run, the sequence
counter, the six-step append cycle, the one append path, and the control queue. One
instance per run. The Runtime keeps the run lifecycle, Producer-task supervision, locking
and termination; it constructs the Bus, hands it the run, and delegates each event to it.

Admission is the credit semaphore plus the inbox; the Bus owns both (dissolved the
former per-run state bag onto its deciders — the admission/sequencing/cycle fields onto the
Bus here, the firing fields onto `Firing`, the outcome and identity fields onto the
Runtime). Lifecycle messages skip the semaphore, so a full admission queue cannot starve the
writer's own bookkeeping.

The writer loop coordinates jobs it does not own — starting scheduled Producers (the
Runtime), consulting the TerminationPolicy and the stuck-quiescent guard (the Runtime's
`RunTerminator`) — plus the off-bus writer-stats sidecar; it also reads and writes the run's
phase and last/final-event pointers, which the Runtime owns. The Bus reaches all of these
through a back-reference to the Runtime.

The six steps (kernel + tech §6.2), all synchronous, no awaits, one as-of-N snapshot:
  1 validate/resolve  2 seq+append  3 update Views  4 stage Routes
  5 evaluate Predicates / fire Triggers  6 drain the control queue FIFO.
Cascade-generated control events go on the Bus's `control` deque and run their own full
cycle in step 6, in FIFO generation order (Decision #25).
"""
```

New:

```python
"""The Bus: the single writer that admits events, orders them, and runs the append cycle."""
```

`src/substrate/bus/bus.py`, lines 38–57 as card 033 leaves them, old:

```python
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RunFailureReason,
)
from .._support.encoding import content_hash
from .._support.errors import ReentrantAppendError, describe_error
from .._support.contracts import TriggerContext
from ..record.sidecar import DiagnosticSidecar
from ..event import Event, ProducerRef, build_envelope
from .._support.kinds import RunPhase
from ..runtime.trigger_firing import Firing
from ..runtime.payload_resolution import Emission, Lifecycle, resolve_pending
from ..runtime.subscription_index import SubscriptionIndex
```

New:

```python
from ..encoding import content_hash
from ..event import Event, ProducerRef, build_envelope
from ..event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
)
from ..record.sidecar import DiagnosticSidecar
from ..runtime.lifecycle_events import RunFailureReason
from ..runtime.payload_resolution import Emission, Lifecycle, resolve_pending
from ..runtime.run_result import RunPhase
from ..runtime.subscription_index import SubscriptionIndex
from ..runtime.trigger_firing import Firing
from ..trigger.context import TriggerContext
from ..utils import describe_error
from .exceptions import ReentrantAppendError
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/bus/bus.py'` returns 0
- `grep -qxF '"""The Bus: the single writer that admits events, orders them, and runs the append cycle."""' src/substrate/bus/bus.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/bus/bus.py src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/bus/bus.py src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "bus/bus.py or bus/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py tests/kernel/test_failure_frames.py tests/kernel/test_routes.py tests/kernel/test_liveness.py tests/kernel/test_errors_name_the_value.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, and the checks return 0.

## notes

The `# NOTE:` comment above `class Bus` stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
