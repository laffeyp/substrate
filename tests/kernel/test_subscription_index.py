# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The subscription dispatch index returns the scan's subscribers, in the scan's order (card 370).

The Bus built the per-event subscriber set by scanning every View / Route / Trigger and
calling `Subscription.matches` on each; card 370 replaces that with `SubscriptionIndex`,
built once per run and keyed by event kind and Producer id. This test pins the equivalence
the refactor rests on: for any event, `index.select(event)` is exactly the ordinals the scan
`[i for i, s in enumerate(subs) if s.matches(event)]` selects — same set, same order — so no
recorded frame can move. The reference topology carries a Trigger on several kinds and two
Views on one kind (the card's named case), plus producer-id and overlapping subscriptions, so
the multi-bucket merge and the dedup of a subscriber filed under more than one key are both
exercised.
"""

from __future__ import annotations

from substrate.kernel.subscription_index import SubscriptionIndex
from substrate.kernel.envelope import Event, ProducerRef, Subscription


def _scan(subs: list[Subscription], event: Event) -> list[int]:
    """The old per-event path: the ordinals of every subscription matching the event, in
    registration order — exactly what the three cycle loops computed before the index."""
    return [i for i, s in enumerate(subs) if s.matches(event)]


def _event(kind: str, producer: ProducerRef | None = None) -> Event:
    return Event(seq=1, kind=kind, schema=f"{kind}@1", producer=producer, t=0.0, payload={})


# A topology that mixes every form the index must handle, in a fixed registration order:
#   0  a Trigger on several kinds          (multi-kind: filed under each)
#   1  a View on one kind                  (two Views share this kind -> ordering matters)
#   2  a second View on that same kind
#   3  a Route on a Producer kind
#   4  a subscription on a Producer instance id
#   5  an overlap: the same kind as 1/2 AND a Producer kind (filed under two buckets -> dedup)
#   6  a subscription on both a kind and a Producer the event can match at once (dedup again)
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
    # The card's named case stated directly: a Trigger on several kinds (ordinal 0) and two
    # Views on one kind (ordinals 1, 2). An Alpha event must dispatch to all three, and in
    # registration order — the two Views in the order they were registered, after the Trigger.
    index = SubscriptionIndex(_SUBS)
    alpha = _event("Alpha")
    assert index.select(alpha) == [0, 1, 2, 5]
    assert index.select(alpha) == _scan(_SUBS, alpha)


def test_subscriber_filed_under_two_buckets_appears_once() -> None:
    # Ordinal 5 subscribes to kind "Alpha" AND Producer "worker". An Alpha event from worker
    # matches it through both the kind bucket and the producer bucket; the merge must dedup it
    # and keep ascending order, exactly as a single `matches` call (one include) would.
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
