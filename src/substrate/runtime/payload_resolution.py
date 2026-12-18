# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a message the Bus processes becomes an event: its kind, schema, producer and payloads."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import UNSET, Struct

from ..encoding import SafeCanonical, safe_raw, try_canonical
from ..event import Event, ProducerRef
from ..event.kinds import is_reserved, lifecycle_schema
from ..event.lifecycle import InvalidReason, LifecycleEvent, ProducerEmittedInvalidEvent

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..topology.registration import Registration

BLOB_THRESHOLD_BYTES = 64 * 1024


@dataclass(frozen=True)
class Emission:
    producer: ProducerRef
    emitted: object


@dataclass(frozen=True)
class ExternalEmission:
    kind: str
    canonical: SafeCanonical


@dataclass(frozen=True)
class Lifecycle:
    kind: str
    payload: dict[str, Any]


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


def resolve_pending(
    registration: Registration,
    record: RecordWriter,
    pending: Emission | ExternalEmission | LifecycleEvent | Lifecycle,
) -> ResolvedEvent:
    if isinstance(pending, Emission):
        return _resolve_emission(registration, record, pending)
    if isinstance(pending, ExternalEmission):
        return _resolve_external(record, pending)
    if isinstance(pending, Lifecycle):
        return _resolve_payload_dict(record, pending)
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


def _resolve_payload_dict(record: RecordWriter, message: Lifecycle) -> ResolvedEvent:
    if not is_reserved(message.kind):
        canonical = try_canonical(message.payload)
        if canonical.ok:
            return _resolve_external(record, ExternalEmission(message.kind, canonical))
    return ResolvedEvent(
        kind=message.kind,
        schema=lifecycle_schema(message.kind),
        producer=None,
        recorded_payload=message.payload,
        live_payload=message.payload,
    )


def _resolve_external(record: RecordWriter, external: ExternalEmission) -> ResolvedEvent:
    recorded, live = offload_payload(record, external.canonical)
    return ResolvedEvent(
        kind=external.kind,
        schema=lifecycle_schema(external.kind),
        producer=None,
        recorded_payload=recorded,
        live_payload=live,
    )


def _resolve_emission(
    registration: Registration, record: RecordWriter, emission: Emission
) -> ResolvedEvent:
    version = _declared_version(registration, emission)
    if isinstance(version, InvalidReason):
        return _resolve_invalid(
            record,
            ProducerEmittedInvalidEvent(
                reason=version,
                raw_payload=safe_raw(emission.emitted),
                producer=emission.producer,
            ),
        )
    canonical = try_canonical(emission.emitted)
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
    kind = type(emission.emitted).__name__
    recorded, live = offload_payload(record, canonical)
    return ResolvedEvent(
        kind=kind,
        schema=f"{kind}@{version}",
        producer=emission.producer,
        recorded_payload=recorded,
        live_payload=live,
    )


def _declared_version(registration: Registration, emission: Emission) -> int | InvalidReason:
    emitted = emission.emitted
    kind = type(emitted).__name__
    declared = registration.producer_kinds.get(emission.producer.kind)
    if declared is None or not isinstance(emitted, Struct) or is_reserved(kind):
        return InvalidReason.UNKNOWN_KIND
    if kind not in declared.schemas:
        return InvalidReason.UNKNOWN_KIND
    schema, version = declared.schemas[kind]
    return version if isinstance(emitted, schema) else InvalidReason.SCHEMA_VIOLATION


def _resolve_invalid(record: RecordWriter, invalid: ProducerEmittedInvalidEvent) -> ResolvedEvent:
    resolved = resolve_lifecycle(invalid)
    canonical = try_canonical(resolved.live_payload)
    if not canonical.ok:
        return resolved
    recorded, _ = offload_payload(record, canonical)
    return replace(resolved, recorded_payload=recorded)


def offload_payload(record: RecordWriter, sc: SafeCanonical) -> tuple[Any, Any]:
    if sc.nbytes <= BLOB_THRESHOLD_BYTES:
        return sc.builtins, sc.builtins
    blob_reference = record.put_blob(sc.raw_bytes)
    return {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}, sc.builtins
