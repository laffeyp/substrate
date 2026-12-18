# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Registration a Topology lowers to, and the Budget and Cap a Producer declares."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from msgspec import Struct

from ..event import Subscription
from ..event.lifecycle import TopologyManifest
from ..exceptions import RegistrationError as RegistrationError
from ..producer.definition import ProducerShape
from ..termination.policy import TerminationPolicy
from ..trigger import Cooldown, Ctx, FiringPolicy
from ..view.definition import ViewShape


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
    factory: Callable[[], ProducerShape[Any]]
    deterministic: bool
    author_version: str | None
    export_map: dict[str, str] | None = None
    budget: Budget | None = None


@dataclass(frozen=True)
class TriggerReg:
    id: str
    subscription: Subscription
    on: type
    predicate: Callable[[Ctx[Any]], bool]
    starts: str
    input_builder: Callable[[Ctx[Any]], Any]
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


# NOTE: this is a design with too much indirection. The idea of the Topology as expressed in code
# here is still confused. In the cleanest implementation of this, there would be no registration
# layer the Topology would contain ALL of named theoretical parts, including the Bus (now ownded by
# runtime for some rease), Then the runtime would just runtime.run(topology(bus, views, producers,
# triggers, predicates, events, routes, ... etc)), removing all the uncessary abstraction we have
# here.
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

    def describe(self, registration: Registration) -> TopologyManifest: ...
