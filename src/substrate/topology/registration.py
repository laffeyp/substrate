# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Registration, a deprecated second form of the Topology that no run reads."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from ..event import Subscription
from ..exceptions import RegistrationError as RegistrationError
from ..producer.producer import Body, Budget as Budget, Cap as Cap
from ..termination.policy import TerminationPolicy
from ..trigger import Cooldown, Ctx, FiringPolicy
from ..view.view import ViewShape


@dataclass(frozen=True)
class ProducerKindReg:
    kind: str
    schemas: dict[str, tuple[type, int]]
    factory: Callable[[], Body[Any, Any]]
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
