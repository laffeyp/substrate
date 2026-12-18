# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The View declaration, the name it carries, and the shape of the object it makes."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType, Protocol, runtime_checkable

from ..event import Event, Subscription

ViewName = NewType("ViewName", str)


@runtime_checkable
class ViewShape(Protocol):
    subscription: Subscription
    deterministic: bool

    def update(self, event: Event) -> None: ...
    def value(self) -> object: ...


# NOTE: To me, the view is connected to a bus always, by the Topology. Why then is the bus not a
# parameter of the view class? Elsewhere, is the view a parameter of the Bus?
@dataclass(frozen=True)
class View[T]:
    name: ViewName
    make: Callable[[], Any]
    decode: Callable[[Any], T]
    namespace: str | None = None

    @property
    def wire_name(self) -> ViewName:
        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")
