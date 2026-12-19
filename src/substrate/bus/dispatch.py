# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Dispatch, which finds the Views, Triggers or Routes that an event reaches."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from typing import Protocol

from ..event import Event


class Listener(Protocol):
    @property
    def kinds(self) -> frozenset[str]: ...


def _no_producers(_part: object) -> frozenset[str]:
    return frozenset()


def _positions(names_by_part: Iterable[frozenset[str]]) -> dict[str, list[int]]:
    positions: defaultdict[str, list[int]] = defaultdict(list)
    for position, names in enumerate(names_by_part):
        for name in names:
            positions[name].append(position)
    return positions


class Dispatch[Part: Listener]:
    def __init__(
        self,
        parts: Iterable[Part],
        producers_of: Callable[[Part], frozenset[str]] = _no_producers,
    ) -> None:
        self._parts = tuple(parts)
        self._by_kind = _positions(part.kinds for part in self._parts)
        self._by_producer = _positions(producers_of(part) for part in self._parts)

    def parts_reached_by(self, event: Event) -> list[Part]:
        positions: Sequence[int] = self._by_kind.get(event.kind, ())
        producer = event.producer
        if producer is not None and self._by_producer:
            by_producer = (
                *self._by_producer.get(producer.kind, ()),
                *self._by_producer.get(producer.instance, ()),
            )
            if by_producer:
                positions = sorted({*positions, *by_producer})
        return [self._parts[position] for position in positions]
