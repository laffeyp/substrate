# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The on-disk envelope and its sub-structures — the canonical home for the
core data types (WORKING_AGREEMENT canonical home registry).

Frozen msgspec Structs. The envelope field set is technical spec §3.4; the public
signatures mirror technical spec §16. Frozen is load-bearing: it is how the runtime
enforces input immutability "by construction" (F-PROD-3) — mutating a frozen Struct
raises AttributeError (verified against msgspec 0.21.1).
"""

from __future__ import annotations

from typing import Any

from msgspec import Struct


class ProducerRef(Struct, frozen=True):
    kind: str
    instance: str
    parent: str | None = None


class BlobRef(Struct, frozen=True):
    sha256: str
    bytes: int


class Event(Struct, frozen=True):
    seq: int
    kind: str
    schema: str
    producer: ProducerRef | None
    t: float
    payload: Any


    """
        NOTE: this envelope thing is silly... its cruft on top of the idea of just passing around type data
        It's totally uneccessary.
    
    """
    @classmethod
    def from_envelope(cls, envelope: dict[str, Any]) -> Event:
        producer_fields = envelope.get("producer")
        producer = (
            ProducerRef(
                kind=str(producer_fields.get("kind", "")),
                instance=str(producer_fields.get("instance", "")),
                parent=producer_fields.get("parent"),
            )
            if isinstance(producer_fields, dict)
            else None
        )
        return cls(
            seq=int(envelope["seq"]),
            kind=str(envelope["kind"]),
            schema=str(envelope.get("schema", "")),
            producer=producer,
            t=float(envelope.get("t", 0.0)),
            payload=envelope.get("payload"),
        )

"""
    NOTE: It is not yet clear what this abstraction is for... there is not concept of "subscription"
    in the Topology design... this may be a stray concept we need to clean up eventually. 
"""
class Subscription(Struct, frozen=True):
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()

    def is_empty(self) -> bool:
        return not self.kinds and not self.producers

    def matches(self, event: Event) -> bool:
        if event.kind in self.kinds:
            return True
        p = event.producer
        return p is not None and (p.kind in self.producers or p.instance in self.producers)


def build_envelope(
    seq: int,
    kind: str,
    schema: str,
    producer: dict[str, Any] | None,
    t: float,
    payload: Any,
) -> dict[str, Any]:
    return {
        "seq": seq,
        "kind": kind,
        "schema": schema,
        "producer": producer,
        "t": t,
        "payload": payload,
    }
