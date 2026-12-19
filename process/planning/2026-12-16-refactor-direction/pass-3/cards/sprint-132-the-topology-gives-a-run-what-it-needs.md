---
id: 132
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 132 — the Topology gives a run what it needs without a Registration

## scope

`Topology` gains five members that a run reads in place of a `Registration`: `validate()`, which refuses what no run can drive; `bodies_for_run()`, the body of each Producer; `manifest(bodies)`, the description `RunStarted` carries; and the properties `termination_policy` and `has_wall_clock_cooldown`. `to_registration()` and `describe(registration)` stay for their callers and use the same members. `tests/topology/test_validate.py` covers the refusals and the bodies.

## prerequisites

- 121 (gives a View `kinds` and `producers`)
- 123 (gives a Trigger `firing_policy` and `effective_cooldown`)
- 131 (creates `topology/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Registration`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/registration.py`
- `src/substrate/producer/producer.py`
- `src/substrate/trigger/trigger.py`
- `src/substrate/view/view.py`
- `tests/topology/test_describe.py`
- `tests/topology/test_to_registration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `describe(registration)` gives the `TopologyManifest` it gives today.
- Every refusal of `to_registration()` is a `RegistrationError` with the same text.

## artifact contract

### Files created

- `tests/topology/test_validate.py`

### Files modified

- `src/substrate/topology/topology.py`

### Edits

The old blocks are quoted as card 131 leaves the file, which is the text of `definition.py` after card 068.

**`src/substrate/topology/topology.py`**, the import of `Callable`. Old:

```python
from collections.abc import AsyncIterator, Callable
```

New:

```python
from collections.abc import Callable, Mapping
```

**`src/substrate/topology/topology.py`**, the import of the Producer. Old:

```python
from ..producer.producer import Producer as _Producer
```

New:

```python
from ..producer.producer import Body, Producer as _Producer
```

**`src/substrate/topology/topology.py`**, the import of the Trigger. Old:

```python
from ..trigger import (
    FiringPolicy,
    Logical as _Logical,
    PerEvent as _PerEvent,
    Trigger as _Trigger,
    WallClock as _WallClock,
    WhileTrue as _WhileTrue,
)
```

New:

```python
from ..trigger import Trigger as _Trigger, WallClock as _WallClock
```

**`src/substrate/topology/topology.py`**, `describe` and `_termination_policy`. Old:

```python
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
```

New:

```python
    @property
    def termination_policy(self) -> TerminationPolicy:
        return self.termination or quiescence()

    @property
    def has_wall_clock_cooldown(self) -> bool:
        return any(isinstance(t.effective_cooldown, _WallClock) for t in self.triggers)

    def validate(self) -> None:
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
```

**`src/substrate/topology/topology.py`**, after `manifest`. Old:

```python
            initial_producers=[i.producer.kind for i in self.initial],
        )

    def _termination_policy(self) -> TerminationPolicy:
        return self.termination or quiescence()

    def to_registration(self) -> Registration:
```

New:

```python
            initial_producers=[i.producer.kind for i in self.initial],
        )

    def to_registration(self) -> Registration:
```

**`src/substrate/topology/topology.py`**, in `to_registration`. Old:

```python
        reg.has_wall_clock_cooldown = any(isinstance(t.cooldown, _WallClock) for t in reg.triggers)
```

New:

```python
        reg.has_wall_clock_cooldown = self.has_wall_clock_cooldown
```

**`src/substrate/topology/topology.py`**, in `to_registration`. Old:

```python
        reg.termination = self._termination_policy()
```

New:

```python
        reg.termination = self.termination_policy
```

**`src/substrate/topology/topology.py`**, `_firing_policy` and `_describe_trigger`. Old:

```python
def _firing_policy(trigger: _Trigger[Any, Any]) -> FiringPolicy:
    return trigger.policy or _PerEvent()


def _describe_trigger(trigger: _Trigger[Any, Any]) -> TriggerManifest:
    return TriggerManifest(
        id=trigger.id,
        subscription=sorted(trigger.kinds),
        firing_policy=type(_firing_policy(trigger)).__name__,
```

New:

```python
def _describe_trigger(trigger: _Trigger[Any, Any]) -> TriggerManifest:
    return TriggerManifest(
        id=trigger.id,
        subscription=sorted(trigger.kinds),
        firing_policy=type(trigger.firing_policy).__name__,
```

**`src/substrate/topology/topology.py`**, the head of `_describe_producer`. Old:

```python
def _describe_producer(
    producer: _Producer[Any, Any], registered: ProducerKindReg
) -> ProducerKindManifest:
```

New:

```python
def _describe_producer(producer: _Producer[Any, Any], body: Body[Any, Any]) -> ProducerKindManifest:
```

**`src/substrate/topology/topology.py`**, in `_describe_producer`. Old:

```python
            qualname=registered.factory.__qualname__,
```

New:

```python
            qualname=getattr(body, "__qualname__", type(body).__qualname__),
```

**`src/substrate/topology/topology.py`**, in `_trigger_reg`. Old:

```python
    policy = _firing_policy(trigger)
    cooldown = trigger.cooldown
    if cooldown is None and isinstance(policy, _WhileTrue):
        cooldown = policy.cooldown
    return TriggerReg(
```

New:

```python
    return TriggerReg(
```

**`src/substrate/topology/topology.py`**, the end of `_trigger_reg`. Old:

```python
        policy=policy,
        cooldown=cooldown or _Logical(0),
    )
```

New:

```python
        policy=trigger.firing_policy,
        cooldown=trigger.effective_cooldown,
    )
```

**`src/substrate/topology/topology.py`**, the head of `_build_body`. Old:

```python
def _build_body(producer: _Producer[Any, Any]) -> Callable[..., AsyncIterator[Any]]:
```

New:

```python
def _build_body(producer: _Producer[Any, Any]) -> Body[Any, Any]:
```

**`src/substrate/topology/topology.py`**, the beginning of `_producer_kind_reg`. Old:

```python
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
```

New:

```python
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
    _refuse_unless_registrable(producer)
    body = _build_body(producer)
    return ProducerKindReg(
        kind=str(producer.kind),
```

**`tests/topology/test_validate.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `Topology.validate` refuses before a run, and the bodies a run is given."""

from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any

import pytest
from msgspec import Struct

from substrate.event import Subscription
from substrate.exceptions import RegistrationError
from substrate.producer.producer import Producer
from substrate.route import Route, Slot
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger, WallClock, WhileTrue
from substrate.view.view import View, ViewName


class Draft(Struct, frozen=True):
    words: int


class Loose(Struct):
    words: int


class Reserved(StrEnum):
    KIND = "substrate.writer"


@dataclass
class _DeafProjection:
    subscription: Subscription = Subscription()
    deterministic: bool = True

    def value(self) -> None:
        return None


async def writer(_input: Any) -> Any:
    yield Draft(words=1)


_WRITER = Producer(writer, (Draft,))


def _topology(producer: Any = _WRITER, **declared: Any) -> Topology:
    return Topology(producers=(producer,), initial=(Initial(producer, None),), **declared)


def test_a_topology_a_run_can_drive_is_not_refused() -> None:
    _topology().validate()


@pytest.mark.parametrize(
    ("topology", "message"),
    [
        (_topology(replace(_WRITER, name=Reserved.KIND)), "reserved"),
        (_topology(replace(_WRITER, emits=(Loose,))), "not frozen"),
        (_topology(replace(_WRITER, emits=(int,))), "not a msgspec Struct"),
        (_topology(views=(View(ViewName("deaf"), _DeafProjection, str),)), 'view "deaf"'),
        (_topology(triggers=(Trigger((), _WRITER, lambda context: None),)), "trigger"),
        (_topology(routes=(Route((), Slot(int), int),)), "route"),
        (
            Topology(producers=(_WRITER,), initial=(Initial(Producer(writer, (), key=2), None),)),
            "unknown Producer kind",
        ),
    ],
)
def test_a_topology_no_run_can_drive_is_refused(topology: Topology, message: str) -> None:
    with pytest.raises(RegistrationError, match=message):
        topology.validate()


def test_each_run_gets_its_own_body_of_a_producer_with_state() -> None:
    def make() -> Any:
        async def body(_input: Any) -> Any:
            yield Draft(words=1)

        return body

    topology = _topology(replace(_WRITER, state=make))

    first, second = topology.bodies_for_run(), topology.bodies_for_run()

    assert list(first) == ["writer"]
    assert first["writer"] is not second["writer"]


def test_a_state_factory_that_raises_is_refused_by_name() -> None:
    def broken() -> Any:
        raise OSError("no socket at build time")

    with pytest.raises(RegistrationError, match='"writer".*no socket at build time'):
        _topology(replace(_WRITER, state=broken)).bodies_for_run()


@pytest.mark.parametrize(
    "declared", [{"cooldown": WallClock(1.0)}, {"policy": WhileTrue(WallClock(1.0))}]
)
def test_a_wall_clock_cooldown_is_found_on_the_trigger_and_on_its_policy(declared: Any) -> None:
    trigger = Trigger(Draft, _WRITER, lambda context: None, **declared)

    assert _topology(triggers=(trigger,)).has_wall_clock_cooldown
    assert not _topology().has_wall_clock_cooldown
```

### Content assertions

- `sh -c 'test "$(grep -cE "def (validate|refuse_undeclared|bodies_for_run|manifest|termination_policy|has_wall_clock_cooldown)\(" src/substrate/topology/topology.py)" -eq 6'`
- `sh -c '! grep -nE "_firing_policy|_termination_policy\(|_WhileTrue" src/substrate/topology/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py tests/topology/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py tests/topology/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/runtime tests/record/test_topology_manifest.py tests/test_structure.py` returns 0

## observation contract

None beyond the tests; a run still reads the `Registration` until card 136.

## rules

- 11: a run asks the Topology, and the second copy of the declaration is no longer needed.
- 12: `to_registration` and `describe` use the same checks and the same description, so neither is written twice.
- 14: `validate` refuses and answers nothing; `bodies_for_run` builds and refuses nothing but a factory that raises.
- 16: a Trigger's policy and cooldown are read from the Trigger.

## done criteria

A run can be driven from a Topology's own members.

## notes

`to_registration`, `describe` and `topology/registration.py` go when the group `callers` has moved the last reader to these members; `DECK-run.md` lists the readers. `substrate validate` can then call `validate()`.

`to_registration` checks a Producer's name and schemas before it builds its body, where it built the body first.

A body that is an object without a `__qualname__` was described by the name of the function that wrapped it, `_fixed_factory.<locals>._factory`, and is now described by its class. No committed record or fixture holds that text: `git grep -l "_fixed_factory" -- ':!process'` finds only `topology/definition.py`. The refusals stand in `validate()` and in `to_registration()` until card 153, which makes the second ask the first.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
