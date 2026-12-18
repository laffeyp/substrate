# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Join: a named fan-in that is ready when a keyed group of events reaches a count."""

from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

import msgspec

from ..trigger.context import Ctx, TriggerContext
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
