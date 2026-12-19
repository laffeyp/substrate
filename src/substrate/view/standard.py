# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The standard Views, which fold the events of a kind or a Producer into a value."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field, replace
from enum import StrEnum
from types import MappingProxyType
from typing import Any

import msgspec

from ..event import Event, Subscription
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    recorded_kind,
)
from ..event.lifecycle import (
    ProducerCancelled,
    ProducerCompleted,
    ProducerFailed,
    ProducerStarted,
)
from ..producer.producer import Producer
from ..utils import kebab
from .view import View, ViewName


class BufferView:
    deterministic = True

    def __init__(self, producer: str) -> None:
        self.subscription = Subscription(producers=frozenset({producer}))
        self._items: list[Any] = []

    def update(self, event: Event) -> None:
        self._items.append(event.payload)

    def value(self) -> list[Any]:
        return list(self._items)


class KindBuffer:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._items: list[Any] = []

    def update(self, event: Event) -> None:
        self._items.append(event.payload)

    def value(self) -> list[Any]:
        return list(self._items)


class KindCount:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._n = 0

    def update(self, event: Event) -> None:
        self._n += 1

    def value(self) -> int:
        return self._n


class PerKindLatest:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._latest: Any = None

    def update(self, event: Event) -> None:
        self._latest = event.payload

    def value(self) -> object:
        return self._latest


class StartedCompletedCounts:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset(
                {
                    PRODUCER_STARTED,
                    PRODUCER_COMPLETED,
                    PRODUCER_FAILED,
                    PRODUCER_CANCELLED,
                }
            )
        )
        self._started: dict[str, int] = {}
        self._ended: dict[str, int] = {}

    def update(self, event: Event) -> None:
        payload = event.payload if isinstance(event.payload, dict) else {}
        ref = payload.get("producer")
        kind = ref.get("kind") if isinstance(ref, dict) else None
        if kind is None:
            return
        bucket = self._started if event.kind == PRODUCER_STARTED else self._ended
        bucket[kind] = bucket.get(kind, 0) + 1

    def value(self) -> MappingProxyType[str, dict[str, int]]:
        return MappingProxyType({"started": dict(self._started), "ended": dict(self._ended)})


@dataclass(frozen=True)
class InstanceCounts:
    started: Counter[str] = field(default_factory=Counter)
    ended: Counter[str] = field(default_factory=Counter)


def _view_name(derived: str, pinned: StrEnum | None) -> ViewName:
    return ViewName(derived if pinned is None else pinned.value)


def _append_payload(payloads: list[Any], event: Event) -> list[Any]:
    payloads.append(event.payload)
    return payloads


def _append_event(events: list[Event], event: Event) -> list[Event]:
    events.append(event)
    return events


def _count_instance(counts: InstanceCounts, event: Event) -> InstanceCounts:
    instance = Counter([msgspec.to_builtins(event.payload)["producer"]["kind"]])
    if event.kind == PRODUCER_STARTED:
        return replace(counts, started=counts.started + instance)
    return replace(counts, ended=counts.ended + instance)


def kind_buffer[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[tuple[E, ...]]:
    return View(
        _view_name(f"kind-buffer-{kebab(of.__name__)}", name),
        list,
        lambda payloads: msgspec.convert(payloads, tuple[of, ...]),  # type: ignore[valid-type]
        on=of,
        fold=_append_payload,
    )


def kind_count(of: type[msgspec.Struct], name: StrEnum | None = None) -> View[int]:
    return View(
        _view_name(f"kind-count-{kebab(of.__name__)}", name),
        int,
        int,
        on=of,
        fold=lambda count, _event: count + 1,
    )


def kind_latest[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[E | None]:
    return View(
        _view_name(f"kind-latest-{kebab(of.__name__)}", name),
        lambda: None,
        lambda payload: None if payload is None else msgspec.convert(payload, of),
        on=of,
        fold=lambda _previous, event: event.payload,
    )


def producer_buffer[In, Out](
    producer: Producer[In, Out], name: StrEnum | None = None
) -> View[tuple[Out, ...]]:
    emitted = {recorded_kind(event_type): event_type for event_type in producer.emits}

    def decode(events: list[Event]) -> tuple[Out, ...]:
        return tuple(msgspec.convert(event.payload, emitted[event.kind]) for event in events)

    return View(
        _view_name(f"producer-buffer-{producer.kind}", name),
        list,
        decode,
        on=producer,
        fold=_append_event,
    )


def started_completed_counts(name: StrEnum | None = None) -> View[InstanceCounts]:
    return View(
        _view_name("started-completed-counts", name),
        InstanceCounts,
        lambda counts: counts,
        on=(ProducerStarted, ProducerCompleted, ProducerFailed, ProducerCancelled),
        fold=_count_instance,
    )
