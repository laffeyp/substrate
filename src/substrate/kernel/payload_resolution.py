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

from .constants import BLOB_THRESHOLD_BYTES
from .encoding import SafeCanonical, safe_raw, try_canonical
from .kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    PRODUCER_EMITTED_INVALID,
    InvalidReason,
    is_reserved,
)

if TYPE_CHECKING:
    from .log.record_writer import RecordWriter
    from .registration import Registration


@dataclass(frozen=True)
class Emission:
    """A Producer payload emission (credit-gated)."""

    producer: dict[str, Any]
    emitted: Any


@dataclass(frozen=True)
class Lifecycle:
    """A runtime control-plane event (bypasses credits)."""

    kind: str
    payload: dict[str, Any]


def resolve_pending(
    registration: Registration, record: RecordWriter, pending: Emission | Lifecycle
) -> tuple[str, str, dict[str, Any] | None, Any, Any]:
    """Returns (kind, schema, env_producer, disk_payload, memory_payload).
    disk_payload goes into the envelope on the record; memory_payload goes into the
    Event object fed to views, routes, and triggers.  They differ only when the
    payload exceeds the blob threshold — the disk side gets a BlobRef stub, the
    memory side keeps the full inline data."""
    if isinstance(pending, Lifecycle):
        # Externally injected events (resume_event, inject_event: any kind outside the
        # reserved namespace) carry payloads from outside the topology; an oversized one is
        # offloaded like an emission (a 100 KB resume_event was written
        # inline, a 2 MB one failed the frame). The kernel's own lifecycle frames are small
        # by construction and skip the extra canonicalization.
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
    # a Producer emission — validate at the bus boundary (technical §8.1)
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
        # Guarded canonicalization (the shared sanitize-or-log path): a non-canonical
        # emission becomes a recorded ProducerEmittedInvalidEvent, never a crash.
        sc = try_canonical(emitted)
        if sc.ok:
            version = kind_registration.schemas[event_kind][1]  # type: ignore[union-attr]
            # Blob-offload oversized payloads BEFORE framing (technical §3.7 / §3.3):
            # write-ahead the blob, replace the disk payload with a BlobRef. Frames
            # stay bounded; the in-memory payload keeps the full data so triggers and
            # views always see the real fields.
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
    # `raw` is canonical-safe by construction (safe_raw); an oversized one is offloaded.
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
    """Returns (disk_payload, memory_payload).  When the canonical payload fits under
    BLOB_THRESHOLD_BYTES both are sc.builtins.  When it exceeds the threshold the disk
    payload is a BlobRef stub ({"$blob":..,"bytes":n}) written write-ahead to the blob
    store, while the memory payload stays as sc.builtins so triggers, views, and routes
    always see the real fields (technical §3.7)."""
    if sc.nbytes <= BLOB_THRESHOLD_BYTES:
        return sc.builtins, sc.builtins
    blob_reference = record.put_blob(sc.raw_bytes)
    return {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}, sc.builtins
