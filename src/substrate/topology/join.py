# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""joins — `Join`, the named fan-in (refactor stage 9, composition).

A fan-in counts a group of events of one kind until the group reaches a size: "a round is done when
its N verdicts are in". It was spelled as inline arithmetic at each call site,
`len([v for v in <view> if key(v) == <current key>]) >= n`. `Join` names it.

`Join` is a View plus a predicate, built on the public interfaces only: it reads a declaration
`View` (the View over the joined kind) and answers the predicate "the current event's group has
reached `count`". No kernel primitive backs it; the specification keeps progress gating a pattern.

It serves both trigger APIs. The raw API (`b.trigger(predicate=..., input_builder=...)`) hands a
`TriggerContext`: `ready(ctx)` / `group(ctx)`. The declaration API (`Trigger(when=..., input=...)`)
hands a typed `Ctx[E]`: `ready_in(c)` / `group_in(c)`. `key` reads one event as a payload mapping on
both sides (the View's items are payload dicts; the typed current event is converted to one).
"""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

import msgspec

from substrate._support.contracts import TriggerContext
from ..trigger.context import Ctx
from ..view.definition import View

__all__ = ["Join"]


def _whole_view(_event: Mapping[str, Any]) -> Hashable:
    return None


@dataclass(frozen=True)
class Join:
    on: type
    view: View[Any]
    count: int
    key: Callable[[Mapping[str, Any]], Hashable] = _whole_view

    @property
    def kind(self) -> str:
        return self.on.__name__

    def _select(self, items: Iterable[Mapping[str, Any]], group: Hashable) -> list[Any]:
        return [
            v
            for v in items
            if self.key(v if isinstance(v, Mapping) else msgspec.to_builtins(v)) == group
        ]

    def group(self, ctx: TriggerContext) -> list[Any]:
        return self._select(ctx.views[self.view.wire_name].value(), self.key(ctx.event.payload))

    def ready(self, ctx: TriggerContext) -> bool:
        return len(self.group(ctx)) >= self.count

    def group_in(self, c: Ctx[Any]) -> list[Any]:
        return self._select(c[self.view], self.key(msgspec.to_builtins(c.event)))

    def ready_in(self, c: Ctx[Any]) -> bool:
        return len(self.group_in(c)) >= self.count
