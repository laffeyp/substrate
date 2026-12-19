# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""TopologyBuilder, the deprecated way to declare a Topology one part at a time."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self

from ..producer.producer import Producer
from ..route import Route
from ..termination.policy import TerminationPolicy
from ..trigger import Trigger
from ..view.view import View
from .topology import Initial, Topology


class TopologyBuilder:
    def __init__(self) -> None:
        self._producers: list[Producer[Any, Any]] = []
        self._views: list[View[Any]] = []
        self._triggers: list[Trigger[Any, Any]] = []
        self._routes: list[Route[Any, Any]] = []
        self._initial: list[Initial[Any]] = []
        self._external: list[type[Any]] = []
        self._termination: TerminationPolicy | None = None
        self._baseline: dict[str, Any] = {}

    def add_producer[In, Out](self, producer: Producer[In, Out]) -> Producer[In, Out]:
        self._producers.append(producer)
        return producer

    def add_view[T](self, view: View[T]) -> View[T]:
        self._views.append(view)
        return view

    def add_trigger[E, In](self, trigger: Trigger[E, In]) -> Trigger[E, In]:
        self._triggers.append(trigger)
        return trigger

    def add_route[E, S](self, route: Route[E, S]) -> Route[E, S]:
        self._routes.append(route)
        return route

    def add_initial[In](self, initial: Initial[In]) -> Initial[In]:
        self._initial.append(initial)
        return initial

    def add_external[E](self, event_type: type[E]) -> type[E]:
        self._external.append(event_type)
        return event_type

    def set_termination(self, policy: TerminationPolicy) -> Self:
        self._termination = policy
        return self

    def set_baseline(self, mapping: Mapping[str, Any]) -> Self:
        self._baseline = dict(mapping)
        return self

    def build(self) -> Topology:
        return Topology(
            producers=tuple(self._producers),
            views=tuple(self._views),
            triggers=tuple(self._triggers),
            routes=tuple(self._routes),
            initial=tuple(self._initial),
            termination=self._termination,
            baseline=dict(self._baseline),
            external=tuple(self._external),
        )
