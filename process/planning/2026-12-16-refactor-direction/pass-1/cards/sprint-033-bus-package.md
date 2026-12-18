# Sprint 033 — `bus.py` becomes the package `bus/`

---
id: 033
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `src/substrate/bus.py` to `src/substrate/bus/bus.py` and create `src/substrate/bus/__init__.py`, which exports `Bus`. The checkable property: `substrate.bus` is a package that states its name, and every importer of `substrate.bus` keeps working.

## prerequisites

- 003, 012

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "Package faces"
- `src/substrate/bus.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- only import lines change in the module
- no module the Bus imports at run time imports `substrate.bus`; `runtime/execution.py` and `runtime/producer_supervisor.py` do, and the Bus imports neither; no cycle

## artifact contract

### Files created

- `src/substrate/bus/__init__.py`
- `src/substrate/bus/bus.py`, moved from `src/substrate/bus.py`

### Files modified

- none

### Edits

Run `mkdir -p src/substrate/bus` and `git mv src/substrate/bus.py src/substrate/bus/bus.py`.

`src/substrate/bus/bus.py`, lines 38–62, old:

```python
from ._support.kinds import (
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
from ._support.encoding import content_hash
from ._support.errors import ReentrantAppendError, describe_error
from ._support.contracts import TriggerContext
from .record.sidecar import DiagnosticSidecar
from .event import Event, ProducerRef, build_envelope
from ._support.kinds import RunPhase
from .runtime.trigger_firing import Firing
from .runtime.payload_resolution import Emission, Lifecycle, resolve_pending
from .runtime.subscription_index import SubscriptionIndex

if TYPE_CHECKING:
    from .record.record_writer import RecordWriter
    from .runtime.execution import Runtime
    from .topology.registration import Registration
```

New:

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

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..runtime.execution import Runtime
    from ..topology.registration import Registration
```

Create `src/substrate/bus/__init__.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Bus part: the single writer every event of a run passes through."""

from .bus import Bus

__all__ = ["Bus"]
```

### Content assertions

- `test ! -e src/substrate/bus.py` returns 0
- `grep -q "^class Bus:" src/substrate/bus/bus.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/bus/bus.py src/substrate/bus/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "bus/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime.py tests/kernel/test_failure_frames.py tests/kernel/test_routes.py tests/kernel/test_subscription_index.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`bus/` replaces `bus.py`, `substrate.bus` gives `Bus`, and the checks return 0.

## notes

**Card 221 follows this card directly.** `tests/kernel/test_errors_name_the_value.py:95` reads `bus.py` from disk and fails from this card until 221 points it at `bus/bus.py`, so this card does not run that file. Cards 003 and 012, which 221 also needs, are built before this one. Card 035 finishes both files, and adds `ReentrantAppendError` to the face. `pyproject.toml` needs no change: its contracts name `substrate.bus`, which is now the package.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
