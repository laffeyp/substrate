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
from .protocols import Producer, TriggerContext, View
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
    factory: Callable[[], Producer]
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
    views: dict[str, View] = field(default_factory=dict)
    triggers: list[TriggerReg] = field(default_factory=list)
    routes: list[RouteReg] = field(default_factory=list)
    initials: list[InitialReg] = field(default_factory=list)
    termination: TerminationPolicy | None = None
    baseline: dict[str, Any] = field(default_factory=dict)
    has_wall_clock_cooldown: bool = False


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


# ─────────────────────────────────────────────────────────────────────────────
# Fragment, Initial, Topology, and translation helpers — merged from
# declaration.py (r4:912-917). The declaration holds no run state: a fresh View
# and a fresh firing policy are minted per run, so one declaration runs many times.
# ─────────────────────────────────────────────────────────────────────────────

from dataclasses import dataclass as _dc, field as _field, replace as _replace  # noqa: E402
from enum import Enum as _Enum  # noqa: E402

import msgspec as _msgspec  # noqa: E402

from .kinds import is_reserved as _is_reserved  # noqa: E402
from .names import _wire_kind  # noqa: E402
from .errors import describe_error as _describe_error  # noqa: E402
from .envelope import Subscription as _Subscription  # noqa: E402
from .names import _always as _always_pred  # noqa: F401,E402  (re-export stability)
from .producer import Body as _Body, Embedded as _Embedded, Producer as _Producer  # noqa: E402
from .route import Route as _Route  # noqa: E402
from .trigger import (  # noqa: E402
    Ctx as _Ctx,
    Logical as _Logical,
    PerEvent as _PerEvent,
    Trigger as _Trigger,
    WallClock as _WallClock,
    WhileTrue as _WhileTrue,
)
from .view import View as _View  # noqa: E402


@_dc(frozen=True)
class Initial[In]:
    """A run's root Producer and its input, started at open (seq 0)."""

    producer: _Producer[In, Any]
    input: In


@_dc(frozen=True)
class Fragment:
    """A reusable bundle of Producers, Views, Triggers and Routes — no initials, no termination.
    ``namespaced(member)`` returns a copy whose piece names are all prefixed by a closed-enum
    value, so two copies of one Fragment compose without colliding."""

    producers: tuple[_Producer[Any, Any], ...] = ()
    views: tuple[_View[Any], ...] = ()
    triggers: tuple[_Trigger[Any, Any], ...] = ()
    routes: tuple[_Route[Any, Any], ...] = ()

    def namespaced(self, member: _Enum) -> Fragment:
        ns = str(member.value)
        return Fragment(
            producers=tuple(_replace(p, namespace=ns) for p in self.producers),
            views=tuple(_replace(v, namespace=ns) for v in self.views),
            triggers=tuple(_replace(t, namespace=ns) for t in self.triggers),
            routes=tuple(_replace(r, namespace=ns) for r in self.routes),
        )


@_dc(frozen=True)
class Topology:
    """A frozen, validated arrangement of the pieces. The constructor refuses a malformed
    topology before any run. ``to_registration()`` lowers it to the ``Registration``
    ``Runtime.run(self)`` drives."""

    producers: tuple[_Producer[Any, Any], ...]
    views: tuple[_View[Any], ...] = ()
    triggers: tuple[_Trigger[Any, Any], ...] = ()
    routes: tuple[_Route[Any, Any], ...] = ()
    initial: tuple[Initial[Any], ...] = ()
    termination: Any = None  # TerminationPolicy, resolved function-local to keep layers clean
    baseline: dict[str, Any] = _field(default_factory=dict)
    external: tuple[type[Any], ...] = ()

    def __post_init__(self) -> None:
        kinds = [p.kind for p in self.producers]
        if len(set(kinds)) != len(kinds):
            raise ValueError(f"two Producers derive one kind; pin a name or key: {kinds}")
        emitted = {e.__name__ for p in self.producers for e in p.emits}
        emitted |= {x.__name__ for x in self.external}
        ids = [t.id for t in self.triggers]
        if len(set(ids)) != len(ids):
            raise ValueError(f"two Triggers derive one id; name their `when` functions: {ids}")
        route_ids = [r.id for r in self.routes]
        if len(set(route_ids)) != len(route_ids):
            raise ValueError(f"two Routes derive one id; name them: {route_ids}")
        for t in self.triggers:
            if t.start not in self.producers:
                raise ValueError(f"trigger {t.id}: starts undeclared producer {t.start.kind}")
            for k in t._on_kinds:
                if k.__name__ not in emitted:
                    raise ValueError(
                        f"trigger {t.id}: no producer emits {k.__name__} "
                        f"(declare it in Topology(external=...) if it arrives from outside)"
                    )
        for r in self.routes:
            for k in r._on_kinds:
                if k.__name__ not in emitted:
                    raise ValueError(f"route {r.id}: no producer emits {k.__name__}")
        if not self.initial:
            raise ValueError("topology has no initial producer (nothing to do)")

    def as_fragment(self) -> Fragment:
        """This arrangement without its initials and termination."""
        return Fragment(self.producers, self.views, self.triggers, self.routes)

    def to_registration(self) -> Registration:
        """The run structure the Runtime drives, built straight from this declaration's frozen
        fields. Called once per run."""
        from ..termination import quiescence as _quiescence

        reg = Registration()
        for p in self.producers:
            reg.producer_kinds[p.kind] = _producer_kind_reg(p)
        for i in self.initial:
            reg.initials.append(InitialReg(i.producer.kind, i.input))
        for v in self.views:
            view = v.make()
            if view.subscription.is_empty():
                raise RegistrationError(
                    f'view "{v.wire_name}": subscription is empty; subscribe to a kind/producer '
                    f"(both empty is never an implicit subscribe-to-everything)."
                )
            reg.views[v.wire_name] = view
        for t in self.triggers:
            kinds = frozenset(_wire_kind(k) for k in t._on_kinds)
            event_type = t.on if not isinstance(t.on, tuple) else t._on_kinds[0]
            subscription = _Subscription(kinds=kinds)
            if subscription.is_empty():
                raise RegistrationError(
                    f'trigger "{t.id}": subscription is empty; subscribe to a kind/producer.'
                )
            policy = t.policy or _PerEvent()
            cooldown = t.cooldown
            if cooldown is None and isinstance(policy, _WhileTrue):
                cooldown = policy.cooldown
            cooldown = cooldown or _Logical(0)
            if isinstance(cooldown, _WallClock):
                reg.has_wall_clock_cooldown = True
            reg.triggers.append(
                TriggerReg(
                    t.id,
                    subscription,
                    _lower(t.when, event_type),
                    t.start.kind,
                    _lower(t.input, event_type),
                    policy,
                    cooldown,
                )
            )
        for r in self.routes:
            kinds = frozenset(_wire_kind(k) for k in r._on_kinds)
            subscription = _Subscription(kinds=kinds)
            if subscription.is_empty():
                raise RegistrationError(f'route "{r.id}": subscription is empty.')
            reg.routes.append(
                RouteReg(
                    r.id,
                    subscription,
                    r.into.wire_name,
                    _lower_transform(r.transform, r._on_kinds[0], r.into.of),
                )
            )
        reg.baseline.update(self.baseline)
        reg.termination = self.termination or _quiescence()
        for treg in reg.triggers:
            if treg.starts not in reg.producer_kinds:
                raise RegistrationError(
                    f'trigger "{treg.id}": starts="{treg.starts}" — unknown Producer kind.'
                )
        for init in reg.initials:
            if init.kind not in reg.producer_kinds:
                raise RegistrationError(f'initial "{init.kind}" — unknown Producer kind.')
        return reg


def _fixed_factory(start: Any) -> Any:
    """A factory that hands back `start`, carrying its identity onto the factory so the
    RunStarted manifest names the actual producer."""

    def _factory() -> Any:
        return start

    _factory.__qualname__ = getattr(start, "__qualname__", _factory.__qualname__)
    _factory.__name__ = getattr(start, "__name__", _factory.__name__)
    return _factory


def _producer_kind_reg(p: _Producer[Any, Any]) -> ProducerKindReg:
    """One Producer declaration as the kernel's registration of its kind."""
    export_map: dict[str, str] | None = None
    validate_factory = False
    if p.state is not None:
        try:
            body = p.state()
        except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{p.kind}": its factory raised when built ({_describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc

        def _factory(_b: _Body[Any, Any] = body) -> Any:
            return _b

        _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)
        factory: Any = _factory
        validate_factory = True
    else:
        if isinstance(p, _Embedded):
            export_map = dict(p.substrate.export_map)
            factory = _fixed_factory(p.substrate.start())
        else:
            factory = _fixed_factory(p.body)
    kind = str(p.kind)
    if _is_reserved(kind):
        raise RegistrationError(
            f'producer_kind "{kind}": Producer kinds MUST NOT use the reserved '
            f'"substrate." prefix (F-OBS-5).'
        )
    schema_map: dict[str, tuple[type, int]] = {}
    for s in p.emits:
        if not (isinstance(s, type) and issubclass(s, _msgspec.Struct)):
            raise RegistrationError(
                f'producer_kind "{kind}": schema {s!r} is not a msgspec Struct.'
            )
        if not getattr(s, "__struct_config__").frozen:
            raise RegistrationError(
                f'producer_kind "{kind}".schemas: {s.__name__} is not frozen.\n'
                f"  Producer event schemas must be declared with frozen=True so the\n"
                f"  runtime can enforce input immutability by construction (F-PROD-3)."
            )
        if _is_reserved(s.__name__):
            raise RegistrationError(
                f'producer_kind "{kind}": event kind "{s.__name__}" collides with the '
                f"reserved namespace."
            )
        schema_map[s.__name__] = (s, p.schema_version)
    if validate_factory:
        try:
            factory()
        except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{kind}": its factory raised when built ({_describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc
    return ProducerKindReg(
        kind, schema_map, factory, p.deterministic, p.author_version, export_map, p.budget
    )


def _lower(f: Any, on: type) -> Any:
    """Wrap a context callback written against ``Ctx[E]`` so the kernel can call it with the raw
    ``TriggerContext``."""

    def call(raw: Any) -> Any:
        return f(_Ctx(raw, on))

    return call


def _lower_transform[E, S](f: Any, on: type[E], _slot_of: type[S]) -> Any:
    """Wrap a Route transform written against the typed payload ``E`` so the kernel can call it
    with the raw Event (it reads ``event.payload`` and decodes it to ``E``)."""

    def call(event: Any) -> Any:
        return f(_msgspec.convert(event.payload, on))

    return call
