# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Payload resolution: how a message the Bus took off its inbox becomes a frame's kind, schema,
producer and payloads (technical §3.7, §8.1).

A Producer emission is checked at the Bus boundary against the kinds and schemas its Producer
registered; a non-canonical or ill-typed one becomes a recorded ProducerEmittedInvalidEvent,
never a crash. A payload over BLOB_THRESHOLD_BYTES is written to the blob store ahead of its
frame, and the frame carries a BlobRef; the in-memory payload keeps the full data. Writes no
state of its own; the one side effect is `RecordWriter.put_blob`."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from .._support.limits import BLOB_THRESHOLD_BYTES
from .._support.encoding import SafeCanonical, safe_raw, try_canonical
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_EMITTED_INVALID,
    InvalidReason,
    is_reserved,
)

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..topology.registration import Registration


@dataclass(frozen=True)
class Emission:
    producer: dict[str, Any]
    emitted: Any


@dataclass(frozen=True)
class Lifecycle:
    kind: str
    payload: dict[str, Any]


def resolve_pending(
    registration: Registration, record: RecordWriter, pending: Emission | Lifecycle
) -> tuple[str, str, dict[str, Any] | None, Any, Any]:
    if isinstance(pending, Lifecycle):
        if not is_reserved(pending.kind):
            sc = try_canonical(pending.payload)
            if sc.ok:
                disk_payload, _ = offload_payload(record, sc)
                return (
                    pending.kind,
                    f"{pending.kind}@{LIFECYCLE_SCHEMA_VERSION}",
                    None,
                    disk_payload,
                    pending.payload,
                )
        return (
            pending.kind,
            f"{pending.kind}@{LIFECYCLE_SCHEMA_VERSION}",
            None,
            pending.payload,
            pending.payload,
        )
    producer_reference = pending.producer
    emitted = pending.emitted
    kind_registration = registration.producer_kinds.get(producer_reference["kind"])
    event_kind = type(emitted).__name__
    invalid: InvalidReason | None = None
    at_path: str | None = None
    if kind_registration is None or not isinstance(emitted, Struct) or is_reserved(event_kind):
        invalid = InvalidReason.UNKNOWN_KIND
    elif event_kind not in kind_registration.schemas or not isinstance(
        emitted, kind_registration.schemas[event_kind][0]
    ):
        invalid = (
            InvalidReason.UNKNOWN_KIND
            if event_kind not in kind_registration.schemas
            else InvalidReason.SCHEMA_VIOLATION
        )
    if invalid is None:
        sc = try_canonical(emitted)
        if sc.ok:
            version = kind_registration.schemas[event_kind][1]  # type: ignore[union-attr]
            disk_payload, memory_payload = offload_payload(record, sc)
            return (
                event_kind,
                f"{event_kind}@{version}",
                producer_reference,
                disk_payload,
                memory_payload,
            )
        invalid, at_path = sc.reason, sc.at_path
        raw = sc.raw
    else:
        raw = safe_raw(emitted)
    wrapper: dict[str, Any] = {
        "reason": invalid,
        "raw_payload": raw,
        "producer": producer_reference,
    }
    if at_path is not None:
        wrapper["at_path"] = at_path
    wsc = try_canonical(wrapper)
    disk_wrapper = offload_payload(record, wsc)[0] if wsc.ok else wrapper
    return (
        PRODUCER_EMITTED_INVALID,
        f"{PRODUCER_EMITTED_INVALID}@{LIFECYCLE_SCHEMA_VERSION}",
        None,
        disk_wrapper,
        wrapper,
    )


def offload_payload(record: RecordWriter, sc: SafeCanonical) -> tuple[Any, Any]:
    if sc.nbytes <= BLOB_THRESHOLD_BYTES:
        return sc.builtins, sc.builtins
    blob_reference = record.put_blob(sc.raw_bytes)
    return {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}, sc.builtins
