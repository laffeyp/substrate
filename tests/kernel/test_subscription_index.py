# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the subscription index selects the same subscribers, in the same order, as a scan."""

from __future__ import annotations

from substrate.runtime.subscription_index import SubscriptionIndex
from substrate.event import Event, ProducerRef, Subscription


def _scan(subs: list[Subscription], event: Event) -> list[int]:
    return [i for i, s in enumerate(subs) if s.matches(event)]


def _event(kind: str, producer: ProducerRef | None = None) -> Event:
    return Event(seq=1, kind=kind, schema=f"{kind}@1", producer=producer, t=0.0, payload={})


_SUBS: list[Subscription] = [
    Subscription(kinds=frozenset({"Alpha", "Beta", "Gamma"})),
    Subscription(kinds=frozenset({"Alpha"})),
    Subscription(kinds=frozenset({"Alpha"})),
    Subscription(producers=frozenset({"worker"})),
    Subscription(producers=frozenset({"01INSTANCE"})),
    Subscription(kinds=frozenset({"Alpha"}), producers=frozenset({"worker"})),
    Subscription(kinds=frozenset({"Beta"}), producers=frozenset({"worker"})),
]


def test_index_matches_scan_across_event_shapes() -> None:
    index = SubscriptionIndex(_SUBS)
    producerless = [
        _event("Alpha"),
        _event("Beta"),
        _event("Gamma"),
        _event("Unsubscribed"),
    ]
    with_producer = [
        _event("Alpha", ProducerRef(kind="worker", instance="01INSTANCE")),
        _event("Alpha", ProducerRef(kind="worker", instance="01OTHER")),
        _event("Beta", ProducerRef(kind="worker", instance="01OTHER")),
        _event("Gamma", ProducerRef(kind="idle", instance="01INSTANCE")),
        _event("Unsubscribed", ProducerRef(kind="idle", instance="01OTHER")),
        _event("Unsubscribed", ProducerRef(kind="worker", instance="01INSTANCE")),
    ]
    for event in [*producerless, *with_producer]:
        assert index.select(event) == _scan(_SUBS, event), event.kind


def test_index_returns_scan_order_on_the_card_shape() -> None:
    index = SubscriptionIndex(_SUBS)
    alpha = _event("Alpha")
    assert index.select(alpha) == [0, 1, 2, 5]
    assert index.select(alpha) == _scan(_SUBS, alpha)


def test_subscriber_filed_under_two_buckets_appears_once() -> None:
    index = SubscriptionIndex(_SUBS)
    event = _event("Alpha", ProducerRef(kind="worker", instance="01OTHER"))
    selected = index.select(event)
    assert selected == _scan(_SUBS, event)
    assert selected.count(5) == 1
    assert selected == sorted(selected)


def test_empty_index_and_no_match_return_empty() -> None:
    assert SubscriptionIndex([]).select(_event("Alpha")) == []
    index = SubscriptionIndex(_SUBS)
    assert index.select(_event("Nope")) == []
    assert index.select(_event("Nope", ProducerRef(kind="nobody", instance="01X"))) == []
