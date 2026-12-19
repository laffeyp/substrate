# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Topology, Initial and Fragment: a run's declaration, its Registration and its description."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import InitVar, dataclass as _dc, field as _field, replace as _replace
from enum import Enum as _Enum
from pathlib import Path
from typing import Any, Unpack

import msgspec as _msgspec

from ..bus import Bus
from ..event import Event, Subscription as _Subscription
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved, recorded_kind
from ..event.lifecycle import (
    Fingerprint,
    ProducerKindManifest,
    RouteManifest,
    TopologyManifest,
    TriggerManifest,
)
from ..exceptions import RegistrationError
from ..producer.producer import Body, Producer as _Producer
from ..route import Route as _Route
from ..termination.policy import TerminationPolicy, quiescence
from ..trigger import Trigger as _Trigger, WallClock as _WallClock
from ..utils import describe_error as _describe_error
from ..view.view import View as _View
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg
from .run_result import RunResult
from .runtime import RunOptions, Runtime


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


@_dc(frozen=True)
class Topology:
    producers: tuple[_Producer[Any, Any], ...] = ()
    views: tuple[_View[Any], ...] = ()
    triggers: tuple[_Trigger[Any, Any], ...] = ()
    routes: tuple[_Route[Any, Any], ...] = ()
    initial: tuple[Initial[Any], ...] = ()
    termination: TerminationPolicy | None = None
    baseline: dict[str, Any] = _field(default_factory=dict)
    external: tuple[type[Any], ...] = ()
    includes: InitVar[tuple[Topology, ...]] = ()
    bus: Bus = _field(init=False, repr=False, compare=False)

    def __post_init__(self, includes: tuple[Topology, ...]) -> None:
        for parts in ("producers", "views", "triggers", "routes", "external"):
            included = [part for topology in includes for part in getattr(topology, parts)]
            object.__setattr__(self, parts, (*getattr(self, parts), *included))
        kinds = [p.kind for p in self.producers]
        if len(set(kinds)) != len(kinds):
            raise ValueError(f"two Producers derive one kind; pin a name or key: {kinds}")
        ids = [t.id for t in self.triggers]
        if len(set(ids)) != len(ids):
            raise ValueError(f"two Triggers derive one id; name their `when` functions: {ids}")
        route_ids = [r.id for r in self.routes]
        if len(set(route_ids)) != len(route_ids):
            raise ValueError(f"two Routes derive one id; name them: {route_ids}")
        if self.initial:
            self._refuse_unconnected()
        bus = Bus(self.producers, self.views, self.triggers, self.routes)
        object.__setattr__(self, "bus", bus)

    def _refuse_unconnected(self) -> None:
        emitted = {e.__name__ for p in self.producers for e in p.emits}
        emitted |= {x.__name__ for x in self.external}
        for t in self.triggers:
            if t.start not in self.producers:
                raise ValueError(f"trigger {t.id}: starts undeclared producer {t.start.kind}")
            for k in t.event_types:
                if k.__name__ not in emitted:
                    raise ValueError(
                        f"trigger {t.id}: no producer emits {k.__name__} "
                        f"(declare it in Topology(external=...) if it arrives from outside)"
                    )
        for r in self.routes:
            for k in r.event_types:
                if k.__name__ not in emitted:
                    raise ValueError(f"route {r.id}: no producer emits {k.__name__}")

    async def run(
        self,
        record_root: Path | str,
        *,
        name: str | None = None,
        persistent: bool = False,
        **options: Unpack[RunOptions],
    ) -> RunResult:
        return await Runtime(record_root, persistent=persistent, **options).run(self, name=name)

    async def resume(
        self, record_root: Path | str, initial: Initial[Any], **options: Unpack[RunOptions]
    ) -> RunResult:
        return await Runtime(record_root, persistent=True, **options).resume_with(self, initial)

    def namespaced(self, member: _Enum) -> Topology:
        ns = str(member.value)
        return Topology(
            producers=tuple(_replace(p, namespace=ns) for p in self.producers),
            views=tuple(_namespaced_view(v, ns) for v in self.views),
            triggers=tuple(
                _replace(t, namespace=ns, start=_replace(t.start, namespace=ns))
                for t in self.triggers
            ),
            routes=tuple(_namespaced_route(r, ns) for r in self.routes),
            external=self.external,
        )

    def as_fragment(self) -> Fragment:
        return Fragment(self.producers, self.views, self.triggers, self.routes)

    @property
    def termination_policy(self) -> TerminationPolicy:
        return self.termination or quiescence()

    @property
    def has_wall_clock_cooldown(self) -> bool:
        return any(isinstance(t.effective_cooldown, _WallClock) for t in self.triggers)

    def validate(self) -> None:
        if not self.initial:
            raise RegistrationError("topology has no initial producer (nothing to do)")
        for producer in self.producers:
            _refuse_unless_registrable(producer)
        for view in self.views:
            if not view.kinds and not view.producers:
                raise RegistrationError(
                    f'view "{view.wire_name}": subscription is empty; subscribe to a kind/producer '
                    f"(both empty is never an implicit subscribe-to-everything)."
                )
        for trigger in self.triggers:
            if not trigger.kinds:
                raise RegistrationError(
                    f'trigger "{trigger.id}": subscription is empty; subscribe to a kind/producer.'
                )
        for route in self.routes:
            if not route.kinds:
                raise RegistrationError(f'route "{route.id}": subscription is empty.')
        for initial in self.initial:
            self.refuse_undeclared(initial)

    def refuse_undeclared(self, initial: Initial[Any]) -> None:
        if initial.producer.kind not in {producer.kind for producer in self.producers}:
            raise RegistrationError(f'initial "{initial.producer.kind}" — unknown Producer kind.')

    def bodies_for_run(self) -> dict[str, Body[Any, Any]]:
        return {str(producer.kind): _build_body(producer) for producer in self.producers}

    def describe(self, registration: Registration) -> TopologyManifest:
        return self.manifest(
            {kind: registered.factory() for kind, registered in registration.producer_kinds.items()}
        )

    def manifest(self, bodies: Mapping[str, Body[Any, Any]]) -> TopologyManifest:
        producer_kinds = [_describe_producer(p, bodies[p.kind]) for p in self.producers]
        return TopologyManifest(
            producer_kinds=producer_kinds,
            triggers=[_describe_trigger(t) for t in self.triggers],
            routes=[RouteManifest(id=r.id, slot=r.into.wire_name) for r in self.routes],
            views=sorted({v.wire_name for v in self.views}),
            policies=[self.termination_policy.name],
            exports={
                inner: outer
                for described in producer_kinds
                for inner, outer in (described.export_map or {}).items()
            },
            initial_producers=[i.producer.kind for i in self.initial],
        )

    def to_registration(self) -> Registration:
        self.validate()
        reg = Registration()
        for p in self.producers:
            reg.producer_kinds[p.kind] = _producer_kind_reg(p)
        for i in self.initial:
            reg.initials.append(InitialReg(i.producer.kind, i.input))
        for v in self.views:
            reg.views[v.wire_name] = v.for_new_run()
        reg.triggers.extend(_trigger_reg(t) for t in self.triggers)
        reg.has_wall_clock_cooldown = self.has_wall_clock_cooldown
        for r in self.routes:
            reg.routes.append(
                RouteReg(
                    r.id,
                    _Subscription(kinds=r.kinds),
                    r.into.wire_name,
                    _lower_transform(r.transform, r.event_types[0]),
                )
            )
        reg.external_kinds = frozenset(recorded_kind(x) for x in self.external)
        reg.baseline.update(self.baseline)
        reg.termination = self.termination_policy
        return reg


def _namespaced_view(view: _View[Any], namespace: str) -> _View[Any]:
    sources = tuple(
        _replace(source, namespace=namespace) if isinstance(source, _Producer) else source
        for source in view.sources
    )
    return _replace(view, namespace=namespace, on=sources)


def _namespaced_route(route: _Route[Any, Any], namespace: str) -> _Route[Any, Any]:
    return _replace(
        route,
        namespace=None if route.name is None else namespace,
        into=_replace(route.into, namespace=namespace),
    )


def _describe_trigger(trigger: _Trigger[Any, Any]) -> TriggerManifest:
    return TriggerManifest(
        id=trigger.id,
        subscription=sorted(trigger.kinds),
        firing_policy=type(trigger.firing_policy).__name__,
        starts=trigger.start.kind,
    )


def _describe_producer(producer: _Producer[Any, Any], body: Body[Any, Any]) -> ProducerKindManifest:
    return ProducerKindManifest(
        kind=producer.kind,
        schema_version=producer.schema_version if producer.emits else 1,
        schemas={
            schema.__name__: _without_descriptions(_msgspec.json.schema(schema))
            for schema in producer.emits
        },
        deterministic=producer.deterministic,
        fingerprint=Fingerprint(
            qualname=getattr(body, "__qualname__", type(body).__qualname__),
            author_version=producer.author_version,
        ),
        export_map=producer.export_map,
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
    return TriggerReg(
        id=trigger.id,
        subscription=_Subscription(kinds=trigger.kinds),
        on=trigger.event_types[0],
        predicate=trigger.when,
        starts=trigger.start.kind,
        input_builder=trigger.input,
        policy=trigger.firing_policy,
        cooldown=trigger.effective_cooldown,
    )


def _fixed_factory[T](body: T) -> Callable[[], T]:

    def _factory() -> T:
        return body

    _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)
    return _factory


def _build_body(producer: _Producer[Any, Any]) -> Body[Any, Any]:
    try:
        return producer.body_for_run()
    except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
        raise RegistrationError(
            f'producer_kind "{producer.kind}": its factory raised when built ({_describe_error(exc)}); a factory '
            "returns the Producer's start callable and must build without side effects"
        ) from exc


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


def _refuse_unless_registrable(producer: _Producer[Any, Any]) -> None:
    kind = str(producer.kind)
    if _is_reserved(kind):
        raise RegistrationError(
            f'producer_kind "{kind}": Producer kinds MUST NOT use the reserved '
            f'"{RESERVED_PREFIX}" prefix (F-OBS-5).'
        )
    for schema in producer.emits:
        _refuse_unless_event_schema(kind, schema)


def _producer_kind_reg(producer: _Producer[Any, Any]) -> ProducerKindReg:
    body = _build_body(producer)
    return ProducerKindReg(
        kind=str(producer.kind),
        schemas={schema.__name__: (schema, producer.schema_version) for schema in producer.emits},
        factory=_fixed_factory(body),
        deterministic=producer.deterministic,
        author_version=producer.author_version,
        export_map=producer.export_map,
        budget=producer.budget,
    )


def _lower_transform[E, S](transform: Callable[[E], S], on: type[E]) -> Callable[[Event], S]:

    def call(event: Event) -> S:
        return transform(_msgspec.convert(event.payload, on))

    return call
