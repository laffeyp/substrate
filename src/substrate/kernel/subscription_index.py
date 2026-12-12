# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The subscription dispatch index (technical §6.5): which subscribers an event matches."""

from __future__ import annotations

from collections.abc import Sequence

from .envelope import Event, Subscription


class SubscriptionIndex:
    """The subscription dispatch index over one fixed list of subscribers (technical §6.5;
    ). Built once per run from the Registration; `select(event)` returns the ordinals
    of exactly the subscribers whose `Subscription.matches(event)` is True — the same set, in
    ascending (registration) order, the per-event scan selected by calling `matches` on every
    subscriber, so the cost per event follows the matches, not the number registered.

    A subscription is filed under each event kind in its `kinds` and under each id in its
    `producers`. `Subscription.matches` (types.py:104) keys on exactly those — the event's
    kind, or its Producer's kind or instance against the `producers` set — and on nothing
    else, so the index is exact: no residual `matches` call is needed in the hot loop.
    Per-event lookup touches at most three buckets (the event's kind, its Producer's kind, its
    Producer's instance); a subscriber filed under more than one is deduped and the merged
    ordinals re-sorted so registration order holds (each individual bucket is already ascending
    and unique, so the common one-bucket case returns it unchanged)."""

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
        """The ordinals matching `event`, ascending. The three cycle loops iterate this
        read-only; a returned bucket is the index's own list (not copied) in the hot path."""
        kind_bucket = self._by_kind.get(event.kind)
        event_producer = event.producer
        if event_producer is None:
            return kind_bucket if kind_bucket is not None else []
        by_producer = self._by_producer
        producer_kind_bucket = by_producer.get(event_producer.kind)
        # instance and kind only collide pathologically (instances are ULIDs); the guard keeps
        # a subscriber filed under that one string from being counted twice.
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
