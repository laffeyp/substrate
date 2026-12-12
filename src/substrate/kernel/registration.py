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
    """A topology is malformed (design §6.1). Raised at build time, before any run."""


class Cap(Struct, frozen=True):
    """One named cap in a `Budget`. `limit` is the ceiling value the runtime enforces; `reason`
    is the human-readable string the breach records: a `substrate.ProducerFailed` whose payload
    carries `budget_exceeded: {axis, limit, reason}` (these docs named a
    `substrate.BudgetExceeded` kind that never existed).
    Named fields keep the enforcement site legible: `budget.wall_seconds.reason` reads as
    the reason for the wall-clock cap, not `budget.wall_seconds[1]` — a positional-tuple
    access that hides which slot is which and can silently swap on refactor.

    `limit` typed `int | float` covers both wall-clock caps (seconds, typically float) and
    event-count caps (integer count of an event kind). msgspec preserves the input type
    on the wire.
    """

    limit: int | float
    reason: str


class Budget(Struct, frozen=True):
    """A producer_kind's declared resource caps. All caps optional; None means unbounded
    on that axis. Additive kernel primitive (Sprint 164, amended Sprint 166 to use the
    named `Cap` struct at the reviewer's F6 request; roadmap v2 S1); every existing
    producer without a budget behaves identically.

    `wall_seconds` — `Cap(limit=cap_seconds, reason=...)`. Max elapsed wall-clock from
    `substrate.ProducerStarted` to any terminal for this producer instance. On overrun the
    Producer is stopped and recorded as `substrate.ProducerFailed` with
    `budget_exceeded: {axis: "wall_seconds", limit, reason}`.

    `event_counts` — `{event_kind_name: Cap(limit=cap_count, reason=...)}`. Per-kind cap
    on events of that name that this producer instance may emit; names are the event
    Struct's class name. The emission that would pass the cap is not recorded; the Producer
    stops with `substrate.ProducerFailed` carrying
    `budget_exceeded: {axis: "event_counts", kind, limit, reason}`.
    """

    wall_seconds: Cap | None = None
    event_counts: dict[str, Cap] | None = None


@dataclass(frozen=True)
class ProducerKindReg:
    kind: str
    schemas: dict[str, tuple[type, int]]  # event-kind name -> (Struct type, schema_version)
    factory: Callable[[], ProducerShape]
    deterministic: bool
    author_version: str | None
    # composition export map {inner_kind -> outer_schema_name}, read from the embedded
    # substrate's DECLARATION (the single source of truth) — None for a non-embedded kind. The
    # manifest reads this; there is no parallel hand-maintained copy.
    export_map: dict[str, str] | None = None
    # declared resource budget (Sprint 164, additive). None means unbounded — every
    # existing producer_kind. Enforcement is a follow-on runtime sprint; Sprint 164
    # only stores the declaration.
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
    # wire names of the kinds the topology declares `external`: events put on the record from
    # outside (`Runtime.inject_event`, `resume`, `append_at_rest`), which no Producer emits.
    external_kinds: frozenset[str] = frozenset()


class Registrable(Protocol):
    """What the kernel drives from: anything that lowers to the run's `Registration`.
    `declaration.Topology` is the one implementation (`to_registration()` reads its fields)."""

    def to_registration(self) -> Registration: ...


# ── registry (CLI looks topologies up by name) ─────────────────────────────────
_REGISTRY: dict[str, Registrable] = {}


def register_topology(name: str, topology: Registrable) -> None:
    """Register a topology under a name so the CLI can run it by `--topology <name>`."""
    _REGISTRY[name] = topology


def get_topology(name: str) -> Registrable:
    """Look up a topology registered with `register_topology`; raises KeyError if
    unknown (naming the registered topologies)."""
    if name not in _REGISTRY:
        raise KeyError(f"unknown topology {name!r}; registered: {sorted(_REGISTRY)}")
    return _REGISTRY[name]
