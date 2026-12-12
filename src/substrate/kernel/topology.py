# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
# ─────────────────────────────────────────────────────────────────────────────
# Fragment, Initial, Topology, and translation helpers — merged from
# declaration.py (r4:912-917). The declaration holds no run state: a fresh View
# and a fresh firing policy are minted per run, so one declaration runs many times.
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

from typing import Any

from .protocols import EmbeddedShape
from .registration import (
    InitialReg,
    ProducerKindReg,
    Registration,
    RegistrationError,
    RouteReg,
    TriggerReg,
)
from .termination import quiescence

from dataclasses import dataclass as _dc, field as _field, replace as _replace
from enum import Enum as _Enum

import msgspec as _msgspec

from .kinds import is_reserved as _is_reserved
from .names import _wire_kind
from .errors import describe_error as _describe_error
from .envelope import Subscription as _Subscription
from .names import always as _always_pred  # noqa: F401  (re-export stability)
from .producer import Body as _Body, Producer as _Producer
from .route import Route as _Route
from .trigger import (
    Ctx as _Ctx,
    Logical as _Logical,
    PerEvent as _PerEvent,
    Trigger as _Trigger,
    WallClock as _WallClock,
    WhileTrue as _WhileTrue,
)
from .view import View as _View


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
        reg.external_kinds = frozenset(_wire_kind(x) for x in self.external)
        reg.baseline.update(self.baseline)
        reg.termination = self.termination or quiescence()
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
        if isinstance(p, EmbeddedShape):
            export_map = dict(p.export_map)
            factory = _fixed_factory(p.start())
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
