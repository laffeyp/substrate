# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a message the Bus is given becomes an event: its kind, schema, Producer and payloads."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import UNSET, Struct

from ..encoding import SafeCanonical, safe_raw, try_canonical
from ..event import Event, ProducerRef
from ..event.kinds import is_reserved, lifecycle_schema
from ..event.lifecycle import InvalidReason, LifecycleEvent, ProducerEmittedInvalidEvent

if TYPE_CHECKING:
    from ..producer.producer import Producer
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class Emission:
    producer: ProducerRef
    emitted: object


@dataclass(frozen=True)
class ExternalEmission:
    kind: str
    canonical: SafeCanonical


@dataclass(frozen=True)
class ResolvedEvent:
    kind: str
    schema: str
    producer: ProducerRef | None
    recorded_payload: Any
    live_payload: Any

    def recorded_event(self, seq: int, t: float) -> Event:
        return Event(
            seq=seq,
            kind=self.kind,
            schema=self.schema,
            producer=self.producer,
            t=t,
            payload=self.recorded_payload,
        )


def resolve(
    producers: Mapping[str, Producer[Any, Any]],
    record: RecordWriter,
    pending: Emission | ExternalEmission | LifecycleEvent,
) -> ResolvedEvent:
    if isinstance(pending, Emission):
        return _resolve_emission(producers, record, pending)
    if isinstance(pending, ExternalEmission):
        return resolve_external(record, pending)
    return resolve_lifecycle(pending)


def resolve_lifecycle(event: LifecycleEvent) -> ResolvedEvent:
    payload = msgspec.to_builtins(event)
    return ResolvedEvent(
        kind=event.wire_kind,
        schema=lifecycle_schema(event.wire_kind),
        producer=None,
        recorded_payload=payload,
        live_payload=payload,
    )


def resolve_external(record: RecordWriter, external: ExternalEmission) -> ResolvedEvent:
    return ResolvedEvent(
        kind=external.kind,
        schema=lifecycle_schema(external.kind),
        producer=None,
        recorded_payload=_recorded_payload(record, external.canonical),
        live_payload=external.canonical.builtins,
    )


def _resolve_emission(
    producers: Mapping[str, Producer[Any, Any]], record: RecordWriter, emission: Emission
) -> ResolvedEvent:
    emitted = emission.emitted
    version = _declared_version(producers.get(emission.producer.kind), emitted)
    if isinstance(version, InvalidReason):
        return _resolve_invalid(
            record,
            ProducerEmittedInvalidEvent(
                reason=version, raw_payload=safe_raw(emitted), producer=emission.producer
            ),
        )
    canonical = try_canonical(emitted)
    if canonical.reason is not None:
        return _resolve_invalid(
            record,
            ProducerEmittedInvalidEvent(
                reason=InvalidReason(canonical.reason.value),
                raw_payload=canonical.raw,
                producer=emission.producer,
                at_path=canonical.at_path if canonical.at_path is not None else UNSET,
            ),
        )
    kind = type(emitted).__name__
    return ResolvedEvent(
        kind=kind,
        schema=f"{kind}@{version}",
        producer=emission.producer,
        recorded_payload=_recorded_payload(record, canonical),
        live_payload=canonical.builtins,
    )


def _declared_version(producer: Producer[Any, Any] | None, emitted: object) -> int | InvalidReason:
    kind = type(emitted).__name__
    if producer is None or not isinstance(emitted, Struct) or is_reserved(kind):
        return InvalidReason.UNKNOWN_KIND
    declared = {event_type.__name__: event_type for event_type in producer.emits}.get(kind)
    if declared is None:
        return InvalidReason.UNKNOWN_KIND
    return (
        producer.schema_version if isinstance(emitted, declared) else InvalidReason.SCHEMA_VIOLATION
    )


def _resolve_invalid(record: RecordWriter, invalid: ProducerEmittedInvalidEvent) -> ResolvedEvent:
    resolved = resolve_lifecycle(invalid)
    canonical = try_canonical(resolved.live_payload)
    if not canonical.ok:
        return resolved
    return replace(resolved, recorded_payload=_recorded_payload(record, canonical))


def _recorded_payload(record: RecordWriter, canonical: SafeCanonical) -> object:
    stub = record.offload(canonical)
    return canonical.builtins if stub is None else stub
