# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed context exposed while evaluating a trigger."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import Event, ProducerRef
from ..route import Slot

if TYPE_CHECKING:
    from ..view.view import View, ViewShape


class Ctx[E]:
    def __init__(
        self,
        event: Event,
        on: type[E],
        views: Mapping[str, ViewShape],
        staged: Mapping[str, Any],
        namespace: str | None = None,
    ) -> None:
        self._event = event
        self._on = on
        self._views = views
        self._staged = staged
        self._namespace = namespace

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
            message = self._staged.get(self._held_name(key.wire_name, self._staged))
            return None if message is None else key.decode(message)
        return self._views[self._held_name(key.wire_name, self._views)].value()

    def _held_name(self, wire_name: str, held: Mapping[str, Any]) -> str:
        own = f"{self._namespace}-{wire_name}"
        return own if self._namespace is not None and own in held else wire_name
