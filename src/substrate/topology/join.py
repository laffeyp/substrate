# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Join: a named fan-in that is ready when a keyed group of events reaches a count."""

from __future__ import annotations

from collections.abc import Callable, Hashable, Mapping
from dataclasses import dataclass
from typing import Any

import msgspec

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

    def group(self, context: Ctx[Any]) -> list[Any]:
        key = self._key_of(context.event)
        return [item for item in context[self.view] if self._key_of(item) == key]

    def ready(self, context: Ctx[Any]) -> bool:
        return len(self.group(context)) >= self.count

    def _key_of(self, payload: object) -> Hashable:
        return self.key(payload if isinstance(payload, Mapping) else msgspec.to_builtins(payload))

    def group_in(self, context: Ctx[Any]) -> list[Any]:
        return self.group(context)

    def ready_in(self, context: Ctx[Any]) -> bool:
        return self.ready(context)
