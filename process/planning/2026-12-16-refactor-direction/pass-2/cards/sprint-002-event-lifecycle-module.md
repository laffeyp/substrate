---
id: 002
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 002 — the lifecycle events beside the Event

## scope

Create `src/substrate/event/lifecycle.py` with the twelve lifecycle Structs, the manifest Structs, `INITIAL_TRIGGER_ID`, `RunFailureReason`, `LIFECYCLE_STRUCT_BY_KIND`, `InvalidReason` and the union `LifecycleEvent`, and export them from `event/__init__.py`. The old module stands beside it until card 003.

## prerequisites

- 001 (changes `event/__init__.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `src/substrate/runtime/lifecycle_events.py`
- `src/substrate/encoding.py`
- `src/substrate/event/__init__.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `event/` imports no other package of the library, so no cycle closes.
- Each Struct has the fields, order and defaults it has in `runtime/lifecycle_events.py`.

## artifact contract

### Files created

- `src/substrate/event/lifecycle.py`

### Files modified

- `src/substrate/event/__init__.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/event/lifecycle.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The twelve lifecycle events as frozen Structs, and the manifest a RunStarted carries."""

from __future__ import annotations

from enum import StrEnum
from typing import Any, ClassVar

from msgspec import UNSET, Struct, UnsetType

from .event import ProducerRef
from .kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)

INITIAL_TRIGGER_ID = "__initial__"


class InvalidReason(StrEnum):
    UNKNOWN_KIND = "unknown_kind"
    SCHEMA_VIOLATION = "schema_violation"
    NON_CANONICAL_VALUE = "non_canonical_value"


class RunFailureReason(StrEnum):
    VIEW_FAILURE = "view_failure"
    KERNEL_ERROR = "kernel_error"
    STUCK_QUIESCENT = "stuck_quiescent"


class Fingerprint(Struct, frozen=True):
    qualname: str
    author_version: str | None


class ProducerKindManifest(Struct, frozen=True, omit_defaults=True):
    kind: str
    schema_version: int
    schemas: dict[str, Any]
    deterministic: bool
    fingerprint: Fingerprint
    export_map: dict[str, str] | None = None


class TriggerManifest(Struct, frozen=True):
    id: str
    subscription: list[str]
    firing_policy: str
    starts: str


class RouteManifest(Struct, frozen=True):
    id: str
    slot: str


class TopologyManifest(Struct, frozen=True):
    producer_kinds: list[ProducerKindManifest]
    triggers: list[TriggerManifest]
    routes: list[RouteManifest]
    views: list[str]
    policies: list[str]
    exports: dict[str, str]
    initial_producers: list[str] | UnsetType = UNSET

    def initial_kinds(self) -> list[str]:
        return [] if isinstance(self.initial_producers, UnsetType) else self.initial_producers


class RunStarted(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = RUN_STARTED

    run_id: str
    topology: TopologyManifest
    baseline: Any
    config: Any
    name: str | UnsetType = UNSET
    previous_run_id: str | UnsetType = UNSET


class TriggerFired(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = TRIGGER_FIRED

    trigger_id: str
    firing_key: Any
    factory: str
    instance: str
    input_sha256: str
    resolved_input: Any | UnsetType = UNSET
    input_blob: Any | UnsetType = UNSET


class InputBuildFailed(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = INPUT_BUILD_FAILED

    firing_key: Any
    error: str
    trigger_id: str | UnsetType = UNSET
    route_id: str | UnsetType = UNSET


class ProducerStarted(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = PRODUCER_STARTED

    producer: ProducerRef


class ProducerEmittedInvalidEvent(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = PRODUCER_EMITTED_INVALID

    reason: InvalidReason
    raw_payload: Any
    producer: ProducerRef
    at_path: str | UnsetType = UNSET


class ProducerCompleted(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = PRODUCER_COMPLETED

    producer: ProducerRef


class ProducerFailed(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = PRODUCER_FAILED

    producer: ProducerRef
    error: str
    inner_run_id: str | UnsetType = UNSET
    budget_exceeded: Any | UnsetType = UNSET


class ProducerCancelled(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = PRODUCER_CANCELLED

    producer: ProducerRef
    cause: str | UnsetType = UNSET
    caller: str | UnsetType = UNSET


class InjectionApplied(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = INJECTION_APPLIED

    route_id: str
    target_input_slot: str
    message_sha256: str


class PredicateQuarantined(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = PREDICATE_QUARANTINED

    predicate_id: str
    trigger_id: str
    reason: str
    measured_us: float
    k: int
    error: str | UnsetType = UNSET


class TerminationMatched(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = TERMINATION_MATCHED

    policy: str
    decision: str
    resume_condition: Any | UnsetType = UNSET


class RunFinalised(Struct, frozen=True, omit_defaults=True):
    wire_kind: ClassVar[str] = RUN_FINALISED

    reason: RunFailureReason | UnsetType = UNSET
    view: str | UnsetType = UNSET
    seq: int | UnsetType = UNSET
    error: str | UnsetType = UNSET
    policy: str | UnsetType = UNSET
    finalisation_payload: Any | UnsetType = UNSET
    finalisation_payload_dropped: str | UnsetType = UNSET


LifecycleEvent = (
    RunStarted
    | TriggerFired
    | InputBuildFailed
    | ProducerStarted
    | ProducerEmittedInvalidEvent
    | ProducerCompleted
    | ProducerFailed
    | ProducerCancelled
    | InjectionApplied
    | PredicateQuarantined
    | TerminationMatched
    | RunFinalised
)

LIFECYCLE_STRUCT_BY_KIND: dict[str, type[Struct]] = {
    RUN_STARTED: RunStarted,
    TRIGGER_FIRED: TriggerFired,
    INPUT_BUILD_FAILED: InputBuildFailed,
    PRODUCER_STARTED: ProducerStarted,
    PRODUCER_EMITTED_INVALID: ProducerEmittedInvalidEvent,
    PRODUCER_COMPLETED: ProducerCompleted,
    PRODUCER_FAILED: ProducerFailed,
    PRODUCER_CANCELLED: ProducerCancelled,
    INJECTION_APPLIED: InjectionApplied,
    PREDICATE_QUARANTINED: PredicateQuarantined,
    TERMINATION_MATCHED: TerminationMatched,
    RUN_FINALISED: RunFinalised,
}
```

**`src/substrate/event/__init__.py`**, line 3. Old:

```python
"""The Event part: the Event, its envelope, the Subscription, and the lifecycle kind strings."""
```

New:

```python
"""The Event part: the Event, the lifecycle events, the Subscription and the kind strings."""
```

**`src/substrate/event/__init__.py`**, the end of the imports and the start of `__all__`. Old:

```python
    is_reserved,
    lifecycle_schema,
)

__all__ = [
    "BlobRef",
    "Event",
    "ProducerRef",
    "Subscription",
    "build_envelope",
```

New:

```python
    is_reserved,
    lifecycle_schema,
)
from .lifecycle import (
    INITIAL_TRIGGER_ID,
    LIFECYCLE_STRUCT_BY_KIND,
    Fingerprint,
    InjectionApplied,
    InputBuildFailed,
    InvalidReason,
    LifecycleEvent,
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

__all__ = [
    "BlobRef",
    "Event",
    "Fingerprint",
    "INITIAL_TRIGGER_ID",
    "InjectionApplied",
    "InputBuildFailed",
    "InvalidReason",
    "LIFECYCLE_STRUCT_BY_KIND",
    "LifecycleEvent",
    "PredicateQuarantined",
    "ProducerCancelled",
    "ProducerCompleted",
    "ProducerEmittedInvalidEvent",
    "ProducerFailed",
    "ProducerKindManifest",
    "ProducerRef",
    "ProducerStarted",
    "RouteManifest",
    "RunFailureReason",
    "RunFinalised",
    "RunStarted",
    "Subscription",
    "TerminationMatched",
    "TopologyManifest",
    "TriggerFired",
    "TriggerManifest",
    "build_envelope",
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, lines 49–52 of the target tree. Old:

```
  event/
    __init__.py
    event.py
    kinds.py
```

New:

```
  event/
    __init__.py
    event.py
    kinds.py
    lifecycle.py
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import typing, substrate.event.lifecycle as l; raise SystemExit(set(typing.get_args(l.LifecycleEvent)) != set(l.LIFECYCLE_STRUCT_BY_KIND.values()))"`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event.lifecycle as new, substrate.runtime.lifecycle_events as old; raise SystemExit(any(s.__struct_fields__ != old.LIFECYCLE_STRUCT_BY_KIND[k].__struct_fields__ for k, s in new.LIFECYCLE_STRUCT_BY_KIND.items()))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/event/lifecycle.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/event` returns 0

## observation contract

None; nothing in the library reads the new module yet.

## rules

- 11: the events live in the part that owns them, `event/lifecycle.py`, which imports only `.event` and `.kinds`.
- 13: the union is written the way `FiringPolicy` and `FsyncPolicy` are, `LifecycleEvent = (RunStarted | TriggerFired | …)`.
- 16: a fixed set of choices is an enum, `class InvalidReason(StrEnum)`.

## done criteria

The module exists with the twelve Structs and the two joined names, the face of `event/` exports them, and the tree in `FORM-substrate.md` lists the file.

## notes

The definitions are those of `runtime/lifecycle_events.py`, lines 33–203, with no body changed. `InvalidReason` is `encoding.py:21–24`. Between this card and card 003 two sets of these classes exist; no code mixes them, because every importer still names the old module. `InvalidReason` stays in `encoding.py` as well until card 033; both are `StrEnum`s of the same strings, so they compare equal by value.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and the one tree line, one concept.
