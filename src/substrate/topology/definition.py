# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Topology, Initial and Fragment: a run's declaration, its Registration and its description."""

from __future__ import annotations

from collections.abc import AsyncIterable, Callable
from dataclasses import dataclass as _dc, field as _field, replace as _replace
from enum import Enum as _Enum
from typing import Any

import msgspec as _msgspec

from ..event import Event, Subscription as _Subscription
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved
from ..event.lifecycle import (
    Fingerprint,
    ProducerKindManifest,
    RouteManifest,
    TopologyManifest,
    TriggerManifest,
)
from ..exceptions import RegistrationError
from ..producer.definition import EmbeddedShape, Producer as _Producer
from ..route import Route as _Route
from ..termination.policy import TerminationPolicy, quiescence
from ..trigger import (
    FiringPolicy,
    Logical as _Logical,
    PerEvent as _PerEvent,
    Trigger as _Trigger,
    WallClock as _WallClock,
    WhileTrue as _WhileTrue,
)
from ..utils import describe_error as _describe_error
from ..view.definition import View as _View
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg


@_dc(frozen=True)
class Initial[In]:
    producer: _Producer[In, Any]
    input: In


# NOTE: The idea of a Fragment is completely uneccessary. Eventually this will be removed, and we
# can just pass arount the Topology itself instead of this indirection.
@_dc(frozen=True)
class Fragment:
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


# NOTE: here we see that the Topology is still not expressed as simply as possible. some of its
# parts have been taken away from it, in a sense - the bus for example, should be here. It is part
# of the topolgy, not part of the runtime.
@_dc(frozen=True)
class Topology:
    producers: tuple[_Producer[Any, Any], ...]
    views: tuple[_View[Any], ...] = ()
    triggers: tuple[_Trigger[Any, Any], ...] = ()
    routes: tuple[_Route[Any, Any], ...] = ()
    initial: tuple[Initial[Any], ...] = ()
    termination: TerminationPolicy | None = None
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
        return Fragment(self.producers, self.views, self.triggers, self.routes)

    def describe(self, registration: Registration) -> TopologyManifest:
        producer_kinds = [
            _describe_producer(p, registration.producer_kinds[p.kind]) for p in self.producers
        ]
        return TopologyManifest(
            producer_kinds=producer_kinds,
            triggers=[_describe_trigger(t) for t in self.triggers],
            routes=[RouteManifest(id=r.id, slot=r.into.wire_name) for r in self.routes],
            views=sorted({v.wire_name for v in self.views}),
            policies=[self._termination_policy().name],
            exports={
                inner: outer
                for described in producer_kinds
                for inner, outer in (described.export_map or {}).items()
            },
            initial_producers=[i.producer.kind for i in self.initial],
        )

    def _termination_policy(self) -> TerminationPolicy:
        return self.termination or quiescence()

    def to_registration(self) -> Registration:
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
        reg.triggers.extend(_trigger_reg(t) for t in self.triggers)
        reg.has_wall_clock_cooldown = any(isinstance(t.cooldown, _WallClock) for t in reg.triggers)
        for r in self.routes:
            subscription = _Subscription(kinds=_subscribed_kinds(r))
            if subscription.is_empty():
                raise RegistrationError(f'route "{r.id}": subscription is empty.')
            reg.routes.append(
                RouteReg(
                    r.id,
                    subscription,
                    r.into.wire_name,
                    _lower_transform(r.transform, r._on_kinds[0]),
                )
            )
        reg.external_kinds = frozenset(_wire_kind(x) for x in self.external)
        reg.baseline.update(self.baseline)
        reg.termination = self._termination_policy()
        for treg in reg.triggers:
            if treg.starts not in reg.producer_kinds:
                raise RegistrationError(
                    f'trigger "{treg.id}": starts="{treg.starts}" — unknown Producer kind.'
                )
        for init in reg.initials:
            if init.kind not in reg.producer_kinds:
                raise RegistrationError(f'initial "{init.kind}" — unknown Producer kind.')
        return reg


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def _subscribed_kinds(part: _Trigger[Any, Any] | _Route[Any, Any]) -> frozenset[str]:
    return frozenset(_wire_kind(event_type) for event_type in part._on_kinds)


def _firing_policy(trigger: _Trigger[Any, Any]) -> FiringPolicy:
    return trigger.policy or _PerEvent()


def _describe_trigger(trigger: _Trigger[Any, Any]) -> TriggerManifest:
    return TriggerManifest(
        id=trigger.id,
        subscription=sorted(_subscribed_kinds(trigger)),
        firing_policy=type(_firing_policy(trigger)).__name__,
        starts=trigger.start.kind,
    )


def _describe_producer(
    producer: _Producer[Any, Any], registered: ProducerKindReg
) -> ProducerKindManifest:
    return ProducerKindManifest(
        kind=producer.kind,
        schema_version=producer.schema_version if producer.emits else 1,
        schemas={
            schema.__name__: _without_descriptions(_msgspec.json.schema(schema))
            for schema in producer.emits
        },
        deterministic=producer.deterministic,
        fingerprint=Fingerprint(
            qualname=registered.factory.__qualname__,
            author_version=producer.author_version,
        ),
        export_map=_export_map(producer),
    )


def _without_descriptions(schema: object) -> object:
    if isinstance(schema, dict):
        return {
            name: _without_descriptions(value)
            for name, value in schema.items()
            if name != "description"
        }
    if isinstance(schema, list):
        return [_without_descriptions(item) for item in schema]
    return schema


def _trigger_reg(trigger: _Trigger[Any, Any]) -> TriggerReg:
    subscription = _Subscription(kinds=_subscribed_kinds(trigger))
    if subscription.is_empty():
        raise RegistrationError(
            f'trigger "{trigger.id}": subscription is empty; subscribe to a kind/producer.'
        )
    policy = _firing_policy(trigger)
    cooldown = trigger.cooldown
    if cooldown is None and isinstance(policy, _WhileTrue):
        cooldown = policy.cooldown
    return TriggerReg(
        id=trigger.id,
        subscription=subscription,
        on=trigger._on_kinds[0],
        predicate=trigger.when,
        starts=trigger.start.kind,
        input_builder=trigger.input,
        policy=policy,
        cooldown=cooldown or _Logical(0),
    )


def _fixed_factory[T](body: T) -> Callable[[], T]:

    def _factory() -> T:
        return body

    _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)
    return _factory


def _build_body(producer: _Producer[Any, Any]) -> Callable[..., AsyncIterable[Any]]:
    if producer.state is not None:
        try:
            return producer.state()
        except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{producer.kind}": its factory raised when built ({_describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc
    if isinstance(producer, EmbeddedShape):
        return producer.start()
    return producer.body


def _export_map(producer: _Producer[Any, Any]) -> dict[str, str] | None:
    if producer.state is None and isinstance(producer, EmbeddedShape):
        return dict(producer.export_map)
    return None


def _refuse_unless_event_schema(kind: str, schema: type[Any]) -> None:
    if not (isinstance(schema, type) and issubclass(schema, _msgspec.Struct)):
        raise RegistrationError(
            f'producer_kind "{kind}": schema {schema!r} is not a msgspec Struct.'
        )
    if not schema.__struct_config__.frozen:
        raise RegistrationError(
            f'producer_kind "{kind}".schemas: {schema.__name__} is not frozen.\n'
            f"  Producer event schemas must be declared with frozen=True so the\n"
            f"  runtime can enforce input immutability by construction (F-PROD-3)."
        )
    if _is_reserved(schema.__name__):
        raise RegistrationError(
            f'producer_kind "{kind}": event kind "{schema.__name__}" collides with the '
            f"reserved namespace."
        )


def _producer_kind_reg(producer: _Producer[Any, Any]) -> ProducerKindReg:
    body = _build_body(producer)
    kind = str(producer.kind)
    if _is_reserved(kind):
        raise RegistrationError(
            f'producer_kind "{kind}": Producer kinds MUST NOT use the reserved '
            f'"{RESERVED_PREFIX}" prefix (F-OBS-5).'
        )
    for schema in producer.emits:
        _refuse_unless_event_schema(kind, schema)
    return ProducerKindReg(
        kind=kind,
        schemas={schema.__name__: (schema, producer.schema_version) for schema in producer.emits},
        factory=_fixed_factory(body),
        deterministic=producer.deterministic,
        author_version=producer.author_version,
        export_map=_export_map(producer),
        budget=producer.budget,
    )


def _lower_transform[E, S](transform: Callable[[E], S], on: type[E]) -> Callable[[Event], S]:

    def call(event: Event) -> S:
        return transform(_msgspec.convert(event.payload, on))

    return call
