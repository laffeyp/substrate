# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The registration set and the topology registry (design §4.1).

A topology is a `declaration.Topology` value. `Topology.to_registration()` lowers it to the
`Registration` defined here (the producer kinds, views, triggers, routes, initials, termination
and baseline), which the runtime reads to drive the run. The kernel sits below `declaration`, so
it names the one method it calls as the `Registrable` Protocol; a `Topology` satisfies it. The
registry maps a name to a `Registrable` so the CLI can run a bundled one by name.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from msgspec import Struct

from .errors import SubstrateError
from .protocols import ProducerShape, TriggerContext, ViewShape
from ..kernel.envelope import Subscription
from .termination import TerminationPolicy
from .trigger import Cooldown, FiringPolicy


class RegistrationError(SubstrateError):
    pass


class Cap(Struct, frozen=True):
    limit: int | float
    reason: str


class Budget(Struct, frozen=True):
    wall_seconds: Cap | None = None
    event_counts: dict[str, Cap] | None = None


@dataclass(frozen=True)
class ProducerKindReg:
    kind: str
    schemas: dict[str, tuple[type, int]]
    factory: Callable[[], ProducerShape]
    deterministic: bool
    author_version: str | None
    export_map: dict[str, str] | None = None
    budget: Budget | None = None


@dataclass(frozen=True)
class TriggerReg:
    id: str
    subscription: Subscription
    predicate: Callable[[TriggerContext], bool]
    starts: str
    input_builder: Callable[[TriggerContext], Any]
    policy: FiringPolicy
    cooldown: Cooldown


@dataclass(frozen=True)
class RouteReg:
    id: str
    subscription: Subscription
    slot: str
    transform: Callable[[Any], Any]


@dataclass(frozen=True)
class InitialReg:
    kind: str
    input: Any


@dataclass
class Registration:
    producer_kinds: dict[str, ProducerKindReg] = field(default_factory=dict)
    views: dict[str, ViewShape] = field(default_factory=dict)
    triggers: list[TriggerReg] = field(default_factory=list)
    routes: list[RouteReg] = field(default_factory=list)
    initials: list[InitialReg] = field(default_factory=list)
    termination: TerminationPolicy | None = None
    baseline: dict[str, Any] = field(default_factory=dict)
    has_wall_clock_cooldown: bool = False
    external_kinds: frozenset[str] = frozenset()


class Registrable(Protocol):
    def to_registration(self) -> Registration: ...


_REGISTRY: dict[str, Registrable] = {}


def register_topology(name: str, topology: Registrable) -> None:
    _REGISTRY[name] = topology


def get_topology(name: str) -> Registrable:
    if name not in _REGISTRY:
        raise KeyError(f"unknown topology {name!r}; registered: {sorted(_REGISTRY)}")
    return _REGISTRY[name]
