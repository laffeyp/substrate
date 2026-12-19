# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Event and the references it carries, and the deprecated Subscription of old Views."""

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
