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

from substrate.kernel.protocols import TriggerContext
from .kernel.trigger import Ctx
from .kernel.view import View

__all__ = ["Join"]


def _whole_view(_event: Mapping[str, Any]) -> Hashable:
    """The default key: every event in one group, so the join counts the whole View."""
    return None


@dataclass(frozen=True)
class Join:
    """`on`: the event type counted. `view`: the declaration View over those events (items are
    payload mappings or typed Structs, in arrival order). `count`: the group size at which the join
    is ready. `key`: groups an event payload mapping; omitted, the whole View is one group."""

    on: type
    view: View[Any]
    count: int
    key: Callable[[Mapping[str, Any]], Hashable] = _whole_view

    @property
    def kind(self) -> str:
        """The wire kind the join counts (a Subscription's kind name)."""
        return self.on.__name__

    def _select(self, items: Iterable[Mapping[str, Any]], group: Hashable) -> list[Any]:
        # A typed View (`kind_buffer`) holds Structs; `key` always reads a payload mapping, so a
        # Struct is converted for the key test only and the original item is returned.
        return [
            v
            for v in items
            if self.key(v if isinstance(v, Mapping) else msgspec.to_builtins(v)) == group
        ]

    def group(self, ctx: TriggerContext) -> list[Any]:
        """The events in the current event's group, in view order (raw trigger API)."""
        return self._select(ctx.views[self.view.wire_name].value(), self.key(ctx.event.payload))

    def ready(self, ctx: TriggerContext) -> bool:
        """The current event's group has reached `count` (raw trigger API)."""
        return len(self.group(ctx)) >= self.count

    def group_in(self, c: Ctx[Any]) -> list[Any]:
        """The events in the current event's group, in view order (typed `Ctx` API)."""
        return self._select(c[self.view], self.key(msgspec.to_builtins(c.event)))

    def ready_in(self, c: Ctx[Any]) -> bool:
        """The current event's group has reached `count` (typed `Ctx` API)."""
        return len(self.group_in(c)) >= self.count
