# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The subscription dispatch index (technical §6.5): which subscribers an event matches."""

from __future__ import annotations

from collections.abc import Sequence

from ..event import Event, Subscription

"""
    NOTE: Here again is the idea of a subscription, which is nowhere in the original specs
    We need to track down what this really is, and name it accordingly. 
"""
class SubscriptionIndex:
    __slots__ = ("_by_kind", "_by_producer")

    def __init__(self, subscriptions: Sequence[Subscription]) -> None:
        by_kind: dict[str, list[int]] = {}
        by_producer: dict[str, list[int]] = {}
        for ordinal, subscription in enumerate(subscriptions):
            for kind in subscription.kinds:
                by_kind.setdefault(kind, []).append(ordinal)
            for producer in subscription.producers:
                by_producer.setdefault(producer, []).append(ordinal)
        self._by_kind = by_kind
        self._by_producer = by_producer

    def select(self, event: Event) -> list[int]:
        kind_bucket = self._by_kind.get(event.kind)
        event_producer = event.producer
        if event_producer is None:
            return kind_bucket if kind_bucket is not None else []
        by_producer = self._by_producer
        producer_kind_bucket = by_producer.get(event_producer.kind)
        producer_instance_bucket = (
            by_producer.get(event_producer.instance)
            if event_producer.instance != event_producer.kind
            else None
        )
        buckets = [
            bucket
            for bucket in (kind_bucket, producer_kind_bucket, producer_instance_bucket)
            if bucket
        ]
        if not buckets:
            return []
        if len(buckets) == 1:
            return buckets[0]
        seen: set[int] = set()
        merged: list[int] = []
        for bucket in buckets:
            for ordinal in bucket:
                if ordinal not in seen:
                    seen.add(ordinal)
                    merged.append(ordinal)
        merged.sort()
        return merged
