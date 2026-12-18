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
