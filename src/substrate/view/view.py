# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""View, a deterministic fold of the events it listens to into one typed value."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import Any, NewType, Protocol, Self, runtime_checkable

from ..event import Event, Subscription
from ..event.kinds import recorded_kinds, sources_in
from ..producer.producer import Producer

ViewName = NewType("ViewName", str)

type Source = type[Any] | Producer[Any, Any]


@runtime_checkable
class ViewShape(Protocol):
    @property
    def subscription(self) -> Subscription: ...

    @property
    def deterministic(self) -> bool: ...

    def update(self, event: Event) -> None: ...
    def value(self) -> object: ...


@dataclass(eq=False)
class View[T]:
    name: ViewName
    make: Callable[[], Any]
    decode: Callable[[Any], T]
    namespace: str | None = None
    on: Source | tuple[Source, ...] = ()
    fold: Callable[[Any, Event], Any] | None = None
    deterministic: bool = True
    _state: Any = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if bool(self.on) is (self.fold is None):
            raise ValueError(f'view "{self.name}": `on` and `fold` are given together')
        self._state = self.make()

    @property
    def wire_name(self) -> ViewName:
        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")

    @property
    def sources(self) -> tuple[Source, ...]:
        return sources_in(self.on)

    @property
    def kinds(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = getattr(self._state, "subscription", self._state).kinds
            return projected
        return recorded_kinds(source for source in self.sources if isinstance(source, type))

    @property
    def producers(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = getattr(self._state, "subscription", self._state).producers
            return projected
        return frozenset(source.kind for source in self.sources if isinstance(source, Producer))

    @property
    def subscription(self) -> Subscription:
        return Subscription(kinds=self.kinds, producers=self.producers)

    def for_new_run(self) -> Self:
        return replace(self)

    def update(self, event: Event) -> None:
        if self.fold is None:
            self._state.update(event)
        else:
            self._state = self.fold(self._state, event)

    def value(self) -> T:
        return self.decode(self._state.value() if self.fold is None else self._state)
