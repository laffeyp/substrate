# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Slot and Route: where a Route stages a value, and the rule that stages it."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType

import msgspec

from ..event.kinds import recorded_kinds, sources_in
from ..utils import kebab

RouteId = NewType("RouteId", str)


@dataclass(frozen=True)
class Slot[S]:
    of: type[S]
    name: str = ""
    namespace: str | None = None

    @property
    def wire_name(self) -> str:
        base = self.name or kebab(getattr(self.of, "__name__", str(self.of)))
        return base if self.namespace is None else f"{self.namespace}-{base}"

    def decode(self, raw: object) -> S:
        return msgspec.convert(raw, self.of)


@dataclass(frozen=True)
class Route[E, S]:
    on: type[E] | tuple[type[Any], ...]
    into: Slot[S]
    transform: Callable[[E], S]
    name: str | None = None
    namespace: str | None = None

    @property
    def event_types(self) -> tuple[type[Any], ...]:
        return sources_in(self.on)

    @property
    def kinds(self) -> frozenset[str]:
        return recorded_kinds(self.event_types)

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.event_types

    @property
    def id(self) -> RouteId:
        if self.name is not None:
            base = self.name
        else:
            event = "-".join(kebab(event_type.__name__) for event_type in self.event_types)
            base = f"{self.into.wire_name}-on-{event}"
        return RouteId(base if self.namespace is None else f"{self.namespace}-{base}")
