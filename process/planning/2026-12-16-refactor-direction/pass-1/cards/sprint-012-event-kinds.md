# Sprint 012 — `event/kinds.py` holds the lifecycle kind strings and the reserved prefix

---
id: 012
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/event/kinds.py` with the twelve kind strings, `LIFECYCLE_KINDS`, `LIFECYCLE_SCHEMA_VERSION`, `VOCAB_VERSION`, the prefix the kinds begin with, `RESERVED_PREFIX`, and `is_reserved`, which tests a kind for it. `_support/kinds.py` re-exports them. The checkable property: each of the seventeen names is defined once, in `event/kinds.py`.

## prerequisites

- 009, 011

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/_support/kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every kind string, the tuple order and both version values are unchanged
- `event/kinds.py` imports nothing of `substrate`; importing it runs `event/__init__.py`, which imports only `msgspec`; no cycle

## artifact contract

### Files created

- `src/substrate/event/kinds.py`

### Files modified

- `src/substrate/_support/kinds.py`

### Edits

Create `src/substrate/event/kinds.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The reserved lifecycle kinds, the prefix that reserves them, and their two versions."""

from __future__ import annotations

VOCAB_VERSION = "0.8"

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
```

The line numbers below are `src/substrate/_support/kinds.py` as card 009 leaves it.

Line 24, old:

```python
from ..encoding import InvalidReason
```

New:

```python
from ..encoding import InvalidReason
from ..event.kinds import (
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
    is_reserved,
)
```

Lines 48–90, old:

```python
    "is_reserved",
]

VOCAB_VERSION = "0.8"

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
```

New:

```python
    "is_reserved",
]


class RunStatus(StrEnum):
```

### Content assertions

- `grep -q '^RUN_STARTED = "substrate.RunStarted"$' src/substrate/event/kinds.py` returns 0
- `grep -q "^def is_reserved" src/substrate/event/kinds.py` returns 0
- `sh -c '! grep -qE "^(RUN_STARTED|VOCAB_VERSION|LIFECYCLE_KINDS|RESERVED_PREFIX|def is_reserved)" src/substrate/_support/kinds.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/kinds.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/kinds.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/event/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/event/kinds.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "event/kinds.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_vocabulary_parity.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_typed_topology.py tests/kernel/test_external_event.py tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The kind strings live in `event/kinds.py`, the old path gives the same values, and the checks return 0.

## notes

`event/kinds.py` is finished here. Card 045 adds to `event/__init__.py` the names code outside the package imports.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
