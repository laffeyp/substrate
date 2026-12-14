# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed context exposed while evaluating a trigger."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import ProducerRef

if TYPE_CHECKING:
    from ..route import Slot
    from ..view.definition import View


class Ctx[E]:
    def __init__(self, raw: Any, on: type[E]) -> None:
        self._raw = raw
        self._on = on

    @property
    def event(self) -> E:
        return msgspec.convert(self._raw.event.payload, self._on)

    @property
    def seq(self) -> int:
        return int(self._raw.event.seq)

    @property
    def producer(self) -> ProducerRef | None:
        p = self._raw.event.producer
        return p if p is None else p

    @overload
    def __getitem__[T](self, key: "View[T]") -> T: ...

    @overload
    def __getitem__[S](self, key: "Slot[S]") -> S | None: ...

    def __getitem__(self, key: Any) -> Any:
        from ..route import Slot

        if isinstance(key, Slot):
            raw = self._raw.staged.get(key.wire_name)
            return None if raw is None else key.decode(raw)
        return key.decode(self._raw.views[key.wire_name].value())
