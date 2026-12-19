# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The kinds of event types, what an `on` names, and the reserved lifecycle kinds and versions."""

from __future__ import annotations

from collections.abc import Iterable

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


def lifecycle_schema(kind: str) -> str:
    return f"{kind}@{LIFECYCLE_SCHEMA_VERSION}"


def recorded_kind(event_type: type) -> str:
    declared = getattr(event_type, "wire_kind", None)
    return declared if isinstance(declared, str) else event_type.__name__


def recorded_kinds(event_types: Iterable[type]) -> frozenset[str]:
    return frozenset(recorded_kind(event_type) for event_type in event_types)


def sources_in[S](on: S | tuple[S, ...]) -> tuple[S, ...]:
    return on if isinstance(on, tuple) else (on,)
