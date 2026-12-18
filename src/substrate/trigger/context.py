# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed context exposed while evaluating a trigger."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import Event, ProducerRef
from ..route import Slot

if TYPE_CHECKING:
    from ..view.definition import View, ViewShape


@dataclass(frozen=True)
class TriggerContext:
    event: Event
    views: Mapping[str, ViewShape]
    staged: Mapping[str, Any]


class Ctx[E]:
    def __init__(
        self,
        event: Event | TriggerContext,
        on: type[E],
        views: Mapping[str, ViewShape] = MappingProxyType({}),
        staged: Mapping[str, Any] = MappingProxyType({}),
    ) -> None:
        if isinstance(event, TriggerContext):
            views, staged, event = event.views, event.staged, event.event
        self._event = event
        self._on = on
        self._views = views
        self._staged = staged

    @property
    def event(self) -> E:
        return msgspec.convert(self._event.payload, self._on)

    @property
    def seq(self) -> int:
        return self._event.seq

    @property
    def producer(self) -> ProducerRef | None:
        return self._event.producer

    @overload
    def __getitem__[T](self, key: View[T]) -> T: ...

    @overload
    def __getitem__[S](self, key: Slot[S]) -> S | None: ...

    def __getitem__(self, key: View[Any] | Slot[Any]) -> object:
        if isinstance(key, Slot):
            message = self._staged.get(key.wire_name)
            return None if message is None else key.decode(message)
        return key.decode(self._views[key.wire_name].value())
