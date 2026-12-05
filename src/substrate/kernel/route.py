# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Slot and Route — Route targets and the Route declaration (r4:911). Split out of
declaration.py."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import msgspec

from .constants import RouteId, _kebab


@dataclass(frozen=True)
class Slot[S]:
    """A typed Route target. ``c[failure]`` reads ``FailureReason | None`` (a slot can be empty).
    The slot name derives from its type unless given; ``of`` decodes the staged value."""

    of: type[S]
    name: str = ""
    namespace: str | None = None

    @property
    def wire_name(self) -> str:
        base = self.name or _kebab(getattr(self.of, "__name__", str(self.of)))
        return base if self.namespace is None else f"{self.namespace}-{base}"

    def decode(self, raw: Any) -> S:
        return msgspec.convert(raw, self.of)


@dataclass(frozen=True)
class Route[E, S]:
    """On an event of kind ``on``, stage ``transform(payload)`` into ``into`` so a later Trigger's
    input can read it. The id derives as ``<slot>-on-<event>`` unless ``name`` pins it."""

    on: type[E] | tuple[type[Any], ...]
    into: Slot[S]
    transform: Callable[[E], S]
    name: str | None = None
    namespace: str | None = None

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def id(self) -> RouteId:
        if self.name is not None:
            base = self.name
        else:
            event = "-".join(_kebab(k.__name__) for k in self._on_kinds)
            base = f"{self.into.wire_name}-on-{event}"
        return RouteId(base if self.namespace is None else f"{self.namespace}-{base}")
