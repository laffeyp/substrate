# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The typed declaration pieces — a topology as a frozen, validated value built from
typed parts, beside today's procedural ``TopologyBuilder`` (refactor sequence stage 3,
the expand phase of Parallel Change).

This module adds the nine-pieces authoring surface the specifications describe (technical
spec DRAFT 6 §16; design review r3 "Topology construction" / "Names and references" /
"Other builder declarations"): ``Body``/``ContextBody`` (the Producer Protocol an async
generator matches), ``Producer[In, Out]``, ``View[T]``, ``Predicate[E]``, ``Trigger[E, In]``,
``Route[E, S]``, ``Slot[S]``, ``Fragment``, ``Topology``, and the identifier types. Nothing
in the kernel changes: a ``Topology`` carries ``__call__(self, b)`` that translates the
declaration into calls on today's ``TopologyBuilder``, so ``Runtime.run(topology)`` accepts
it unchanged (any ``Callable[[TopologyBuilder], None]`` is already the runtime's contract).

Why these are frozen dataclasses and not msgspec Structs: a Topology is an in-memory
authoring value whose fields hold callables and ``type`` objects (bodies, predicates,
Struct classes), none of which cross the wire — the run record serializes the *derived*
descriptor, never a Topology. A frozen dataclass realises the spec's "frozen declaration"
intent for objects that carry live callables; a Struct is for what is encoded.

Names derive from the code — a Producer from its body function, a Trigger as
``<what-it-starts>-on-<event>``, a View from its type and what it reads — or pin to a closed
``StrEnum`` where the name is a contract on the record. No author-typed string names.
"""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field, replace
from enum import Enum, StrEnum
from typing import Any, NewType, Protocol, overload

import msgspec

from . import api
from .kernel.composition import EmbeddedSubstrate, ExportRule
from .constants import is_reserved
from .errors import describe_error
from .kernel.topology import (
    Budget,
    InitialReg,
    ProducerKindReg,
    Registration,
    RegistrationError,
    RouteReg,
    TriggerReg,
)
from .kernel.triggers import Cooldown, FiringPolicy, Logical, PerEvent, WallClock, WhileTrue

# ── identifier types ────────────────────────────────────────────────────────--
# Names that appear on the record are a public contract. These NewTypes mark the strings
# the runtime computes from the declaration (design review r3, "Names on the record"): the
# derived Producer kind, Trigger id, Route id and View name, the per-instance ULID, and the
# canonical-byte identities. They are `str` at run time (no cost) and distinct to the type
# checker, so a producer kind is never passed where a content hash is wanted.
ProducerKind = NewType("ProducerKind", str)
TriggerId = NewType("TriggerId", str)
RouteId = NewType("RouteId", str)
ViewName = NewType("ViewName", str)
InstanceId = NewType("InstanceId", str)
ContentHash = NewType("ContentHash", str)
CanonicalValue = NewType("CanonicalValue", str)


def _kebab(name: str) -> str:
    """Kebab-case a PascalCase / snake_case identifier, as the design spec requires of derived
    names: ``Candidate`` -> ``candidate``, ``ProducerCompleted`` -> ``producer-completed``."""
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")


def _wire_kind(t: type) -> str:
    """The event kind a Struct type names on the bus. A lifecycle Struct (``lifecycle.py``)
    reserves a dotted kernel kind and carries it as a ``wire_kind`` ClassVar
    (``substrate.ProducerEmittedInvalidEvent``); an application Struct's kind is its class name,
    which has no dot. A declared Trigger or Route may therefore subscribe to a kernel lifecycle
    kind by naming its Struct, and the derived subscription matches the kind the kernel actually
    writes — without that, a dotted kind could not be reached from the typed surface at all, since
    ``__name__`` cannot hold a dot. The Trigger/Route id still kebab-cases ``__name__``, so the
    id reads ``...-on-producer-emitted-invalid-event`` regardless."""
    return str(getattr(t, "wire_kind", t.__name__))


# ── the Producer body Protocols ───────────────────────────────────────────────
# An async generator matches these under mypy --strict (the reference topologies' comment
# that it does not is wrong; design review r3, "The Producer Protocol"). The parameter is
# positional-only, so a body whose parameter is named `inp` still matches — the current
# kernel Protocol takes it by keyword and so rejects that. Body yields the payload Structs the
# Bus wraps into Events; it does not yield Events.
class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


class ContextBody[In, Out](Protocol):
    """A body that needs the run itself (ContextVars / lifecycle); accepted by ``Producer``
    beside ``Body``. The second argument is the run context. Carried here for the forms the
    ensemble does not exercise; the stateless ``Body`` is the common case."""

    def __call__(self, input: In, run: Any, /) -> AsyncIterator[Out]: ...


@dataclass(frozen=True)
class Producer[In, Out]:
    """A Producer declared from its typed body. The kind on the wire is derived from the body
    function's name (leading underscore dropped), with ``key`` appended for N copies of one
    Producer, unless ``name`` pins it to a closed enum (a contract on the record).

    ``emits`` is the tuple of frozen Struct classes the body may yield. ``state`` is a factory
    called once per run for a body that keeps state across firings (``prev_write`` in
    ``tool_loop``); when set, the body it returns is created once per run and shared across the
    Producer's firings, and each run gets its own fresh body. ``deterministic`` gates Level-3a replay; ``budget`` and
    ``author_version`` / ``schema_version`` pass straight through to registration."""

    body: Body[In, Out]
    emits: tuple[type[Out], ...]
    key: object = None
    deterministic: bool = False
    name: StrEnum | None = None
    namespace: str | None = None
    state: Callable[[], Body[In, Out]] | None = None
    budget: Budget | None = None
    author_version: str | None = None
    schema_version: int = 1

    @property
    def kind(self) -> ProducerKind:
        if self.name is not None:
            base = self.name.value
        else:
            raw = getattr(self.body, "__name__", type(self.body).__name__)
            base = _kebab(raw.lstrip("_"))
            if self.key is not None:
                base = f"{base}-{self.key}"
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")


@dataclass(frozen=True, kw_only=True)
class Embedded[In, Out](Producer[In, Out]):
    """A Producer whose body runs an inner substrate and exports only the mapped inner kinds onto
    the outer bus (technical §20). The export map is a field of this declaration, keyed by the
    inner Struct CLASS (``exports={Tick: OuterTick}``); the RunStarted manifest records it in wire
    form (inner kind name -> outer schema name), read straight from ``substrate``. Build one with
    ``Embedded.of``, which derives ``body`` from the same declaration so the map and the Producer
    cannot disagree."""

    substrate: EmbeddedSubstrate

    @classmethod
    def of(
        cls,
        topology: Callable[[api.TopologyBuilder], None],
        emits: tuple[type[Out], ...],
        *,
        exports: Mapping[type, type | ExportRule] | None = None,
        default_export: type | ExportRule | None = None,
        inner_poll_ms: int = 5,
        key: object = None,
        deterministic: bool = False,
        name: StrEnum | None = None,
        namespace: str | None = None,
        budget: Budget | None = None,
        author_version: str | None = None,
        schema_version: int = 1,
    ) -> Embedded[In, Out]:
        sub = EmbeddedSubstrate(topology, exports or {}, default_export, inner_poll_ms)
        return cls(
            body=sub.start(),
            emits=emits,
            key=key,
            deterministic=deterministic,
            name=name,
            namespace=namespace,
            budget=budget,
            author_version=author_version,
            schema_version=schema_version,
            substrate=sub,
        )


# ── View ──────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class View[T]:
    """A declaration-side View handle: its derived name, a factory that mints the runtime View
    (a fresh projection per run), and a ``decode`` that types what ``value()`` returns. Two
    equal declarations are one View. ``make`` is a factory for the same reason a run gets a
    fresh policy — a View accumulates run state, and the declaration must stay reusable."""

    name: ViewName
    make: Callable[[], api.View]
    decode: Callable[[Any], T]
    namespace: str | None = None

    @property
    def wire_name(self) -> ViewName:
        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")


def kind_buffer[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[tuple[E, ...]]:
    """A View over every event of one kind, decoded to a tuple of that Struct. The name derives
    from the kind (``kind-buffer-candidate``) unless pinned."""
    nm = ViewName(name.value if name is not None else f"kind-buffer-{_kebab(of.__name__)}")
    return View(
        nm,
        lambda: api.KindBuffer(of.__name__),
        lambda raw: msgspec.convert(raw, tuple[of, ...]),  # type: ignore[valid-type]
    )


# ── Slot (Route target) ───────────────────────────────────────────────────────
@dataclass(frozen=True)
class Slot[S]:
    """A typed Route target. ``c[failure]`` reads ``FailureReason | None`` (a slot can be empty).
    The slot name derives from its type unless given; ``of`` decodes the staged value."""

    of: type[S]
    name: str = ""
    namespace: str | None = None

    @property
    def wire_name(self) -> str:
        base = self.name or _kebab(getattr(self.of, "__name__", str(self.of)))
        return base if self.namespace is None else f"{self.namespace}-{base}"

    def decode(self, raw: Any) -> S:
        return msgspec.convert(raw, self.of)


# ── TriggerContext wrapper ─────────────────────────────────────────────────────
class Ctx[E]:
    """What a Trigger's ``when`` predicate and ``input`` mapping receive. ``c.event`` is the
    typed payload of the event that fired the Trigger (decoded to the Trigger's event type);
    ``c.seq`` and ``c.producer`` are the envelope's fields; ``c[view]`` reads a View's typed
    value and ``c[slot]`` a Route slot's ``S | None``. One is built per appended event by the
    translation and shared by every callback, as the raw ``TriggerContext`` is."""

    def __init__(self, raw: api.TriggerContext, on: type[E]) -> None:
        self._raw = raw
        self._on = on

    @property
    def event(self) -> E:
        return msgspec.convert(self._raw.event.payload, self._on)

    @property
    def seq(self) -> int:
        return self._raw.event.seq

    @property
    def producer(self) -> api.ProducerRef | None:
        return self._raw.event.producer

    @overload
    def __getitem__[T](self, key: View[T]) -> T: ...
    @overload
    def __getitem__[S](self, key: Slot[S]) -> S | None: ...
    def __getitem__(self, key: View[Any] | Slot[Any]) -> Any:
        if isinstance(key, Slot):
            raw = self._raw.staged.get(key.wire_name)
            return None if raw is None else key.decode(raw)
        return key.decode(self._raw.views[key.wire_name].value())


# ── Predicate ─────────────────────────────────────────────────────────────────
# A Predicate is a cheap gate over the context (the spec keeps it a host-language callable; a
# plain lambda stays legal). `Predicate[E]` names that callable type so a Trigger's `when` can
# be annotated with it and the standard forms below can be combined.
type Predicate[E] = Callable[[Ctx[E]], bool]


def _always(_c: Any) -> bool:
    return True


def completed(p: Producer[Any, Any]) -> Callable[[Any], bool]:
    """A termination/trigger predicate over the raw event: true when ``p`` completes. Reads the
    ``substrate.ProducerCompleted`` lifecycle event's ``producer.kind`` against ``p``'s derived
    kind, so no string is typed by the author."""

    def when(c: Any) -> bool:
        return (
            c.event is not None
            and getattr(c.event, "kind", "") == api.PRODUCER_COMPLETED
            and isinstance(getattr(c.event, "payload", None), dict)
            and c.event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when


# ── Trigger ────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Trigger[E, In]:
    """When an event of kind ``on`` is appended and ``when`` holds over the Views, start ``start``
    with the input ``input`` builds. The id on the wire derives as ``<what-it-starts>-on-<event>``
    (the ratified form), with a ``-<when>`` qualifier when a named predicate tells two Triggers
    on the same event and Producer apart, unless ``name`` pins it. ``on`` may be several kinds
    (``E`` their union). ``policy`` and ``cooldown`` are the kernel's closed sets; a fresh policy
    is minted per run so the declaration holds no run state."""

    on: type[E] | tuple[type[Any], ...]
    start: Producer[In, Any]
    input: Callable[[Ctx[E]], In]
    when: Predicate[E] = _always
    policy: FiringPolicy | None = None
    cooldown: Cooldown | None = None
    name: StrEnum | None = None
    namespace: str | None = None

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def id(self) -> TriggerId:
        if self.name is not None:
            base = self.name.value
        else:
            event = "-".join(_kebab(k.__name__) for k in self._on_kinds)
            when_name = getattr(self.when, "__name__", "<lambda>")
            qualifier = "" if when_name in ("_always", "<lambda>") else f"-{_kebab(when_name)}"
            base = f"{self.start.kind}{qualifier}-on-{event}"
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")


# ── Route ──────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Route[E, S]:
    """On an event of kind ``on``, stage ``transform(payload)`` into ``into`` so a later Trigger's
    input can read it (carrying a failure reason forward). The id derives as ``<slot>-on-<event>``
    unless ``name`` pins it."""

    on: type[E] | tuple[type[Any], ...]
    into: Slot[S]
    transform: Callable[[E], S]
    name: str | None = None
    namespace: str | None = None

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def id(self) -> RouteId:
        if self.name is not None:
            base = self.name
        else:
            event = "-".join(_kebab(k.__name__) for k in self._on_kinds)
            base = f"{self.into.wire_name}-on-{event}"
        return RouteId(base if self.namespace is None else f"{self.namespace}-{base}")


# ── Initial ────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Initial[In]:
    """A run's root Producer and its input, started at open (seq 0)."""

    producer: Producer[In, Any]
    input: In


# ── Fragment ───────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Fragment:
    """A reusable bundle of Producers, Views, Triggers and Routes — no initials, no termination.
    A Fragment is not validated on its own (its Triggers may fire on kinds a sibling emits); only
    the whole ``Topology`` is. ``namespaced(member)`` returns a copy whose piece names are all
    prefixed by a closed-enum value, so two copies of one Fragment compose without colliding."""

    producers: tuple[Producer[Any, Any], ...] = ()
    views: tuple[View[Any], ...] = ()
    triggers: tuple[Trigger[Any, Any], ...] = ()
    routes: tuple[Route[Any, Any], ...] = ()

    def namespaced(self, member: Enum) -> Fragment:
        ns = str(member.value)
        return Fragment(
            producers=tuple(replace(p, namespace=ns) for p in self.producers),
            views=tuple(replace(v, namespace=ns) for v in self.views),
            triggers=tuple(replace(t, namespace=ns) for t in self.triggers),
            routes=tuple(replace(r, namespace=ns) for r in self.routes),
        )


# ── Topology ───────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Topology:
    """A frozen, validated arrangement of the pieces. The constructor refuses a malformed
    topology before any run (two declarations that derive one name; a Trigger starting an
    undeclared Producer; a subscription naming a kind nobody emits and that is not declared
    ``external``). ``__call__`` translates it onto today's ``TopologyBuilder`` so
    ``Runtime.run(self)`` runs it unchanged. The declaration holds no run state: a fresh View
    and a fresh firing policy are minted per run, so one declaration runs many times."""

    producers: tuple[Producer[Any, Any], ...]
    views: tuple[View[Any], ...] = ()
    triggers: tuple[Trigger[Any, Any], ...] = ()
    routes: tuple[Route[Any, Any], ...] = ()
    initial: tuple[Initial[Any], ...] = ()
    termination: api.TerminationPolicy | None = None
    baseline: dict[str, Any] = field(default_factory=dict)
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
        """This arrangement without its initials and termination, for a caller to extend and set
        its own (the compose-a-complete-topology-into-another form)."""
        return Fragment(self.producers, self.views, self.triggers, self.routes)

    def to_registration(self) -> Registration:
        """The run structure the Runtime drives, built straight from this declaration's frozen
        fields: no ``TopologyBuilder`` is made. It yields what ``__call__`` plus
        ``TopologyBuilder.build`` yield (same lowering, same refusals), so the manifest and the
        driving are unchanged. Called once per run: a fresh View, a fresh default firing policy
        and, for a Producer with ``state``, one state body per run are minted here."""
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
            subscription = api.Subscription(kinds=kinds)
            if subscription.is_empty():
                raise RegistrationError(
                    f'trigger "{t.id}": subscription is empty; subscribe to a kind/producer.'
                )
            policy = t.policy or PerEvent()
            # one cooldown enforcement point: a WhileTrue policy's own cooldown lifts to the
            # trigger level when no explicit cooldown is given
            cooldown = t.cooldown
            if cooldown is None and isinstance(policy, WhileTrue):
                cooldown = policy.cooldown
            cooldown = cooldown or Logical(0)
            if isinstance(cooldown, WallClock):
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
            subscription = api.Subscription(kinds=kinds)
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
        reg.termination = self.termination
        for treg in reg.triggers:
            if treg.starts not in reg.producer_kinds:
                raise RegistrationError(
                    f'trigger "{treg.id}": starts="{treg.starts}" — unknown Producer kind.'
                )
        for init in reg.initials:
            if init.kind not in reg.producer_kinds:
                raise RegistrationError(f'initial "{init.kind}" — unknown Producer kind.')
        return reg

    def __call__(self, b: api.TopologyBuilder) -> None:
        for p in self.producers:
            if p.state is not None:
                # `state` is a factory called ONCE per run (this __call__ runs once per run,
                # since Runtime translates the topology each run). The body it returns keeps
                # state across the Producer's firings, so the kernel's per-instance factory
                # must hand back that SAME body every firing — not call the state factory again,
                # which would mint fresh state per firing and kill the guard (prev_write).
                body = p.state()

                def _factory(_b: Body[Any, Any] = body) -> api.Producer:
                    return _b  # type: ignore[return-value]

                _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)

                b.producer_kind(
                    p.kind,
                    schemas=list(p.emits),
                    schema_version=p.schema_version,
                    factory=_factory,
                    deterministic=p.deterministic,
                    author_version=p.author_version,
                    budget=p.budget,
                )
            elif isinstance(p, Embedded):
                b.producer_kind(
                    p.kind,
                    schemas=list(p.emits),
                    schema_version=p.schema_version,
                    embedded=p.substrate,
                    deterministic=p.deterministic,
                    author_version=p.author_version,
                    budget=p.budget,
                )
            else:
                b.producer_kind(
                    p.kind,
                    schemas=list(p.emits),
                    schema_version=p.schema_version,
                    start=p.body,  # type: ignore[arg-type]
                    deterministic=p.deterministic,
                    author_version=p.author_version,
                    budget=p.budget,
                )
        for i in self.initial:
            b.initial(i.producer.kind, input=i.input)
        for v in self.views:
            b.view(v.wire_name, v.make())
        for t in self.triggers:
            kinds = frozenset(_wire_kind(k) for k in t._on_kinds)
            event_type = t.on if not isinstance(t.on, tuple) else t._on_kinds[0]
            b.trigger(
                t.id,
                subscription=api.Subscription(kinds=kinds),
                predicate=_lower(t.when, event_type),
                starts=t.start.kind,
                input_builder=_lower(t.input, event_type),
                policy=t.policy,
                cooldown=t.cooldown,
            )
        for r in self.routes:
            kinds = frozenset(_wire_kind(k) for k in r._on_kinds)
            b.route(
                r.id,
                subscription=api.Subscription(kinds=kinds),
                slot=r.into.wire_name,
                transform=_lower_transform(r.transform, r._on_kinds[0], r.into.of),
            )
        if self.baseline:
            b.baseline(**self.baseline)
        if self.termination is not None:
            b.termination(self.termination)


# ── translation helpers ────────────────────────────────────────────────────────
def _fixed_factory(start: Any) -> Callable[[], api.Producer]:
    """A factory that hands back `start`, carrying its identity onto the factory so the
    RunStarted manifest names the actual producer rather than an opaque wrapper."""

    def _factory() -> api.Producer:
        return start  # type: ignore[no-any-return]

    _factory.__qualname__ = getattr(start, "__qualname__", _factory.__qualname__)
    _factory.__name__ = getattr(start, "__name__", _factory.__name__)
    return _factory


def _producer_kind_reg(p: Producer[Any, Any]) -> ProducerKindReg:
    """One Producer declaration as the kernel's registration of its kind, with the refusals
    ``TopologyBuilder.producer_kind`` applies."""
    export_map: dict[str, str] | None = None
    validate_factory = False
    if p.state is not None:
        # `state` is a factory called ONCE per run (to_registration runs once per run). The body
        # it returns keeps state across the Producer's firings, so the per-instance factory must
        # hand back that SAME body every firing, not call `state` again, which would mint fresh
        # state per firing and kill the guard (prev_write).
        try:
            body = p.state()
        except Exception as exc:  # noqa: BLE001 — author code's error becomes a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{p.kind}": its factory raised when built ({describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc

        def _factory(_b: Body[Any, Any] = body) -> api.Producer:
            return _b  # type: ignore[return-value]

        _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)
        factory: Callable[[], api.Producer] = _factory
        validate_factory = True
    else:
        if isinstance(p, Embedded):
            export_map = dict(p.substrate.export_map)
            factory = _fixed_factory(p.substrate.start())
        else:
            factory = _fixed_factory(p.body)
    kind = str(p.kind)
    if is_reserved(kind):
        raise RegistrationError(
            f'producer_kind "{kind}": Producer kinds MUST NOT use the reserved '
            f'"substrate." prefix (F-OBS-5).'
        )
    schema_map: dict[str, tuple[type, int]] = {}
    for s in p.emits:
        if not (isinstance(s, type) and issubclass(s, msgspec.Struct)):
            raise RegistrationError(
                f'producer_kind "{kind}": schema {s!r} is not a msgspec Struct.'
            )
        if not getattr(s, "__struct_config__").frozen:
            raise RegistrationError(
                f'producer_kind "{kind}".schemas: {s.__name__} is not frozen.\n'
                f"  Producer event schemas must be declared with frozen=True so the\n"
                f"  runtime can enforce input immutability by construction (F-PROD-3)."
            )
        if is_reserved(s.__name__):
            raise RegistrationError(
                f'producer_kind "{kind}": event kind "{s.__name__}" collides with the '
                f"reserved namespace."
            )
        schema_map[s.__name__] = (s, p.schema_version)
    if validate_factory:
        # a factory builds a closure and runs nothing; one that raises is a broken topology
        try:
            factory()
        except Exception as exc:  # noqa: BLE001 — author code's error becomes a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{kind}": its factory raised when built ({describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc
    return ProducerKindReg(
        kind, schema_map, factory, p.deterministic, p.author_version, export_map, p.budget
    )


def _lower[E, R](f: Callable[[Ctx[E]], R], on: type[E]) -> Callable[[api.TriggerContext], R]:
    """Wrap a context callback written against ``Ctx[E]`` so the kernel can call it with the raw
    ``TriggerContext``."""

    def call(raw: api.TriggerContext) -> R:
        return f(Ctx(raw, on))

    return call


def _lower_transform[E, S](
    f: Callable[[E], S], on: type[E], _slot_of: type[S]
) -> Callable[[Any], Any]:
    """Wrap a Route transform written against the typed payload ``E`` so the kernel can call it
    with the raw Event (it reads ``event.payload`` and decodes it to ``E``)."""

    def call(event: Any) -> Any:
        return f(msgspec.convert(event.payload, on))

    return call
