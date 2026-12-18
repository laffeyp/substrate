# Sprint 702 — the kind vocabulary moves to `event/_kind_vocabulary.py`

```yaml
---
id: 702
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as cards 700 and 701 leave it.

## scope

Create `src/substrate/event/_kind_vocabulary.py` holding the kind vocabulary copied from `src/substrate/event/_event.py` lines 91–163 (`VOCAB_VERSION` through `RunPhase`), and change `src/substrate/event/__init__.py` to import those 22 names from `._kind_vocabulary`. The copy left in `_event.py` is removed by card 703. The property to check: each of the 22 names in `substrate.event` is the object `substrate.event._kind_vocabulary` defines, and `__all__` is unchanged.

## prerequisites

- 700 (`event/_event.py` exists)
- 701 (`event/__init__.py` reads as that card leaves it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/event/__init__.py`
- `src/substrate/event/_event.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/event/__init__.py`
- `src/substrate/event/_event.py`

### Invariants

- `process/signals/current.json` is not modified; `VOCAB_VERSION` stays `"0.8"`.
- `src/substrate/event/_event.py` is not modified by this card.
- Lines 91–163 of `_event.py` are carried character for character.
- `__all__` in `event/__init__.py` is not changed.

## artifact contract

### Files created

- `src/substrate/event/_kind_vocabulary.py`

### Files modified

- `src/substrate/event/__init__.py`

### Steps

1. Create `src/substrate/event/_kind_vocabulary.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The kind vocabulary: its version, the reserved lifecycle kinds and the run statuses."""

from __future__ import annotations

import enum as _enum
from enum import StrEnum


VOCAB_VERSION = "0.8"


class InvalidReason(StrEnum):
    UNKNOWN_KIND = "unknown_kind"
    SCHEMA_VIOLATION = "schema_violation"
    NON_CANONICAL_VALUE = "non_canonical_value"


RESERVED_PREFIX = "substrate."

RUN_STARTED = "substrate.RunStarted"
TRIGGER_FIRED = "substrate.TriggerFired"
INPUT_BUILD_FAILED = "substrate.InputBuildFailed"
PRODUCER_STARTED = "substrate.ProducerStarted"
PRODUCER_EMITTED_INVALID = "substrate.ProducerEmittedInvalidEvent"
PRODUCER_COMPLETED = "substrate.ProducerCompleted"
PRODUCER_FAILED = "substrate.ProducerFailed"
PRODUCER_CANCELLED = "substrate.ProducerCancelled"
INJECTION_APPLIED = "substrate.InjectionApplied"
PREDICATE_QUARANTINED = "substrate.PredicateQuarantined"
TERMINATION_MATCHED = "substrate.TerminationMatched"
RUN_FINALISED = "substrate.RunFinalised"

LIFECYCLE_SCHEMA_VERSION = 1

LIFECYCLE_KINDS: tuple[str, ...] = (
    RUN_STARTED,
    TRIGGER_FIRED,
    INPUT_BUILD_FAILED,
    PRODUCER_STARTED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_CANCELLED,
    INJECTION_APPLIED,
    PREDICATE_QUARANTINED,
    TERMINATION_MATCHED,
    RUN_FINALISED,
)


def is_reserved(kind: str) -> bool:
    return kind.startswith(RESERVED_PREFIX)


class RunStatus(StrEnum):
    INCOMPLETE = "incomplete"
    PAUSED = "paused"
    FINALISED = "finalised"
    FAILED = "failed"


class RunFailureReason(StrEnum):
    VIEW_FAILURE = "view_failure"
    KERNEL_ERROR = "kernel_error"
    STUCK_QUIESCENT = "stuck_quiescent"


FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)


class RunPhase(_enum.StrEnum):
    RUNNING = "running"
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        return self in (RunPhase.FINALISED, RunPhase.FAILED)
```

2. In `src/substrate/event/__init__.py`, the first import statement (lines 5–30 as card 701 leaves it) becomes two.

   Old:

```python
from ._event import (
    FAILURE_KINDS,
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
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    BlobRef,
    Event,
    InvalidReason,
    ProducerRef,
    RunFailureReason,
    RunPhase,
    RunStatus,
    build_envelope,
    is_reserved,
)
```

   New:

```python
from ._event import BlobRef, Event, ProducerRef, build_envelope
from ._kind_vocabulary import (
    FAILURE_KINDS,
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
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    InvalidReason,
    RunFailureReason,
    RunPhase,
    RunStatus,
    is_reserved,
)
```

### Content assertions

- `test -f src/substrate/event/_kind_vocabulary.py` returns 0.
- `grep -c '^VOCAB_VERSION = "0.8"$' src/substrate/event/_kind_vocabulary.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.event as e, substrate.event._kind_vocabulary as k; names = [n for n in e.__all__ if n not in ('ProducerRef', 'BlobRef', 'Event', 'Subscription', 'build_envelope')]; assert len(names) == 22 and len(e.__all__) == 27; assert all(getattr(e, n) is getattr(k, n) for n in names); assert substrate.RunStatus is k.RunStatus and substrate.LIFECYCLE_KINDS is k.LIFECYCLE_KINDS"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/__init__.py src/substrate/event/_kind_vocabulary.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/__init__.py src/substrate/event/_kind_vocabulary.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/event/__init__.py src/substrate/event/_kind_vocabulary.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design: the kind strings and `VOCAB_VERSION` are the same values. Conformance and the run records run at the pass close (checklist G).

## done criteria

The kind vocabulary lives in `event/_kind_vocabulary.py`, the package serves its 22 names from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Event, concern "kind vocabulary". The grouping is the one `process/WORKING_AGREEMENT.md` row "The kind vocabulary" already gives these names (deck, Settled 4).
- `RunPhase` must be served from the same module as everywhere else: an `is` comparison against `RunPhase.RUNNING` runs in the Bus. After this card every importer reaches the one in `_kind_vocabulary.py` through `substrate.event`; `_event.py` uses none of these names in its own code.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
