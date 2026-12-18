# Sprint 045 — finish `event/__init__.py` and `route/__init__.py`

---
id: 045
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/event/__init__.py` also exports the sixteen names of `event/kinds.py` that code outside `event/` imports, and `src/substrate/route/__init__.py` also exports `RouteId`, the type of `Route.id`. The checkable property: each face states its names and passes the form checks.

## prerequisites

- 012, 023

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"
- `src/substrate/event/__init__.py`
- `src/substrate/event/kinds.py`
- `src/substrate/route/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `event/kinds.py` imports nothing of `substrate`, so the face closes no cycle
- the names each face exports today stay

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/__init__.py`
- `src/substrate/route/__init__.py`

### Edits

`src/substrate/event/__init__.py`, lines 3–7 as card 011 leaves them, old:

```python
"""The Event part: the Event, its references, its envelope, and the Subscription."""

from .event import BlobRef, Event, ProducerRef, Subscription, build_envelope

__all__ = ["BlobRef", "Event", "ProducerRef", "Subscription", "build_envelope"]
```

New:

```python
"""The Event part: the Event, its envelope, the Subscription, and the lifecycle kind strings."""

from .event import BlobRef, Event, ProducerRef, Subscription, build_envelope
from .kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_KINDS,
    LIFECYCLE_SCHEMA_VERSION,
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
    VOCAB_VERSION,
    is_reserved,
)

__all__ = [
    "BlobRef",
    "Event",
    "ProducerRef",
    "Subscription",
    "build_envelope",
    "INJECTION_APPLIED",
    "INPUT_BUILD_FAILED",
    "LIFECYCLE_KINDS",
    "LIFECYCLE_SCHEMA_VERSION",
    "PREDICATE_QUARANTINED",
    "PRODUCER_CANCELLED",
    "PRODUCER_COMPLETED",
    "PRODUCER_EMITTED_INVALID",
    "PRODUCER_FAILED",
    "PRODUCER_STARTED",
    "RUN_FINALISED",
    "RUN_STARTED",
    "TERMINATION_MATCHED",
    "TRIGGER_FIRED",
    "VOCAB_VERSION",
    "is_reserved",
]
```

`src/substrate/route/__init__.py`, lines 5–7 as card 022 leaves them, old:

```python
from .route import Route, Slot

__all__ = ["Route", "Slot"]
```

New:

```python
from .route import Route, RouteId, Slot

__all__ = ["Route", "RouteId", "Slot"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event as e, substrate.route as r; assert len(e.__all__) == 21 and all(hasattr(e, n) for n in e.__all__); assert r.__all__ == ['Route', 'RouteId', 'Slot']"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/__init__.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/__init__.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/event/__init__.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/event/__init__.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "event/__init__.py or route/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_event_types.py tests/kernel/test_routes.py tests/kernel/test_vocabulary_parity.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both faces meet the form, and the checks return 0.

## notes

Importers still name the defining module, `substrate.event.kinds`. `RESERVED_PREFIX` is left there: `is_reserved` reads it, and outside the package only a test does.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
