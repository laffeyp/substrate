# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Standard Views — deterministic incremental projections over the bus (F-VIEW-2).

Each declares a Subscription; the writer's subscription index consults a View only on
matching events, and calls `update` synchronously in append-cycle step 3 (before any
Route or Predicate). `deterministic` declares participation in N-DET-1.
"""

from __future__ import annotations

from enum import StrEnum
from types import MappingProxyType
from typing import Any

import msgspec

from ..event import Event, Subscription
from .._support.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from .._support.names import ViewName, kebab
from .definition import View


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

    def value(self) -> Any:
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

    def value(self) -> Any:
        return MappingProxyType({"started": dict(self._started), "ended": dict(self._ended)})


def kind_buffer[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[tuple[E, ...]]:
    nm = ViewName(name.value if name is not None else f"kind-buffer-{kebab(of.__name__)}")
    return View(
        nm,
        lambda: KindBuffer(of.__name__),
        lambda raw: msgspec.convert(raw, tuple[of, ...]),  # type: ignore[valid-type]
    )
