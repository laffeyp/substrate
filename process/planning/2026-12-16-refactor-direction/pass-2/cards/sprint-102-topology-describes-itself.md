---
id: 102
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 102 — a Topology builds its own description

## scope

`Topology.describe(registration)` in `topology/definition.py` returns the `TopologyManifest` a run records. It reads the Topology's own parts, and from the registration the bodies already built. `tests/topology/test_describe.py` tests it. The Runtime uses it from card 103.

## prerequisites

- 002 (of `events`; puts the manifest Structs in `event/`)
- 101 (leaves `_fixed_factory`, `_export_map` and `_producer_kind_reg` as used here)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §5
- `docs/specs/technical_spec/draft6.md`, §7, `RunStarted`
- `src/substrate/topology/definition.py`
- `src/substrate/topology/registration.py`
- `src/substrate/runtime/run_manifest.py`
- `src/substrate/event/lifecycle.py`
- `src/substrate/termination/policy.py`

## signal contract

### Emits

- none — behavior-preserving; no run uses the method yet

### Consumes

- the files under `context_files`

### Invariants

- The description equals what `run_manifest` builds for the same Topology, field for field.
- Describing a Topology builds no Producer body.

## artifact contract

### Files created

- `tests/topology/test_describe.py`

### Files modified

- `src/substrate/topology/definition.py`

### Edits

**`src/substrate/topology/definition.py`**, line 3. Old:

```python
"""Topology, Initial and Fragment: the declaration of a run, and its lowering to a Registration."""
```

New:

```python
"""Topology, Initial and Fragment: a run's declaration, its Registration and its description."""
```

**`src/substrate/topology/definition.py`**, in the imports as cards 098 and 101 leave them. Old:

```python
from ..event import Event, Subscription as _Subscription
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved
from ..exceptions import RegistrationError
from ..producer.definition import EmbeddedShape, Producer as _Producer
from ..route import Route as _Route
from ..termination.policy import quiescence
from ..trigger import (
    Logical as _Logical,
```

New:

```python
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
```

**`src/substrate/topology/definition.py`**, the fields of `Topology`. Old:

```python
    termination: Any = None
    baseline: dict[str, Any] = _field(default_factory=dict)
```

New:

```python
    termination: TerminationPolicy | None = None
    baseline: dict[str, Any] = _field(default_factory=dict)
```

**`src/substrate/topology/definition.py`**, in `Topology`, before `to_registration`. Old:

```python
    def as_fragment(self) -> Fragment:
        return Fragment(self.producers, self.views, self.triggers, self.routes)
```

New:

```python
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
```

**`src/substrate/topology/definition.py`**, in `to_registration`. Old:

```python
        reg.termination = self.termination or quiescence()
```

New:

```python
        reg.termination = self._termination_policy()
```

**`src/substrate/topology/definition.py`**, after `_subscribed_kinds`, as cards 096 and 098 leave it. Old:

```python
def _subscribed_kinds(part: _Trigger[Any, Any] | _Route[Any, Any]) -> frozenset[str]:
    return frozenset(_wire_kind(event_type) for event_type in part._on_kinds)
```

New:

```python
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
```

**`src/substrate/topology/definition.py`**, in `_trigger_reg` as card 098 leaves it. Old:

```python
    policy = trigger.policy or _PerEvent()
```

New:

```python
    policy = _firing_policy(trigger)
```

**`tests/topology/test_describe.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the `TopologyManifest` a Topology gives as its own description."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Annotated, Any

from msgspec import Meta, Struct

from substrate.event.lifecycle import (
    Fingerprint,
    RouteManifest,
    TopologyManifest,
    TriggerManifest,
)
from substrate.producer.definition import Producer
from substrate.producer.embedded import Embedded
from substrate.route import Route, Slot
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Once, Trigger
from substrate.view.standard import kind_buffer


class Ping(Struct, frozen=True):
    n: int


class Pong(Struct, frozen=True):
    n: Annotated[int, Meta(description="the number the Ping held")]


async def serve(_: None, /) -> AsyncIterator[Ping]:
    yield Ping(1)


async def answer(ping: Ping, /) -> AsyncIterator[Pong]:
    yield Pong(ping.n)


def _describe(topology: Topology) -> TopologyManifest:
    return topology.describe(topology.to_registration())


def test_a_description_names_every_part_of_the_topology() -> None:
    server = Producer(serve, (Ping,), deterministic=True)
    answerer = Producer(answer, (Pong,), author_version="2.1", schema_version=3)
    topology = Topology(
        producers=(server, answerer),
        views=(kind_buffer(Pong), kind_buffer(Ping)),
        triggers=(
            Trigger(on=(Pong, Ping), start=answerer, input=lambda c: c.event, policy=Once()),
            Trigger(on=Ping, start=server, input=lambda c: None),
        ),
        routes=(Route(on=Ping, into=Slot(int, name="latest"), transform=lambda ping: ping.n),),
        initial=(Initial(server, None),),
    )

    manifest = _describe(topology)

    assert [(kind.kind, kind.schema_version) for kind in manifest.producer_kinds] == [
        ("serve", 1),
        ("answer", 3),
    ]
    assert [kind.deterministic for kind in manifest.producer_kinds] == [True, False]
    assert [kind.fingerprint for kind in manifest.producer_kinds] == [
        Fingerprint(qualname="serve", author_version=None),
        Fingerprint(qualname="answer", author_version="2.1"),
    ]
    assert manifest.triggers == [
        TriggerManifest(
            id="answer-on-pong-ping",
            subscription=["Ping", "Pong"],
            firing_policy="Once",
            starts="answer",
        ),
        TriggerManifest(
            id="serve-on-ping", subscription=["Ping"], firing_policy="PerEvent", starts="serve"
        ),
    ]
    assert manifest.routes == [RouteManifest(id="latest-on-ping", slot="latest")]
    assert manifest.views == ["kind-buffer-ping", "kind-buffer-pong"]
    assert manifest.policies == ["quiescence"]
    assert manifest.exports == {}
    assert manifest.initial_producers == ["serve"]


def test_a_described_schema_leaves_out_descriptions() -> None:
    answerer = Producer(answer, (Pong,))
    topology = Topology(producers=(answerer,), initial=(Initial(answerer, Ping(0)),))

    (described,) = _describe(topology).producer_kinds

    assert described.schemas["Pong"]["$defs"]["Pong"] == {
        "title": "Pong",
        "type": "object",
        "properties": {"n": {"type": "integer"}},
        "required": ["n"],
    }


def test_an_embedded_topology_is_described_with_its_exports() -> None:
    server = Producer(serve, (Ping,))
    inner = Topology(producers=(server,), initial=(Initial(server, None),))
    embedded: Embedded[Any, Any] = Embedded.of(inner, (Pong,), exports={Ping: Pong})
    topology = Topology(producers=(embedded,), initial=(Initial(embedded, {}),))

    manifest = _describe(topology)

    assert manifest.producer_kinds[0].export_map == {"Ping": "Pong"}
    assert manifest.exports == {"Ping": "Pong"}


def test_a_producer_with_state_is_described_by_the_body_built_for_the_run() -> None:
    built: list[str] = []

    def make_body() -> Any:
        built.append("body")
        return answer

    stateful = Producer(serve, (Pong,), state=make_body)
    topology = Topology(producers=(stateful,), initial=(Initial(stateful, None),))

    (described,) = _describe(topology).producer_kinds

    assert described.kind == "serve"
    assert described.fingerprint.qualname == "answer"
    assert built == ["body"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import msgspec; from substrate.conformance.run_checks import BASIC; from substrate.record.record_writer import Interval; from substrate.runtime.run_manifest import run_manifest; reg = BASIC.to_registration(); old = run_manifest(reg, run_id='r', name=None, termination_name=reg.termination.name, fsync=Interval(100), admission=1, budget_us=1, hysteresis_k=1, replay_ceiling='3a'); raise SystemExit(BASIC.describe(reg) != old.topology)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/definition.py tests/topology/test_describe.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/definition.py tests/topology/test_describe.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/topology` returns 0

## observation contract

None; no run reads the description from here yet.

## rules

- 11: the Topology knows its parts, so it describes them; a caller gives it the registration and gets the manifest.
- 14: each kind of part has its own function, `_describe_producer`, `_describe_trigger`, and `describe` only puts them together.
- 16: each default is decided in one place, `_firing_policy(trigger)` and `_termination_policy()`, which the registration reads too; `termination: TerminationPolicy | None` says what the field holds.
- 21: the tests build a Topology and read its description, as the Runtime does, `topology.describe(topology.to_registration())`.

## done criteria

`describe` gives the manifest `run_manifest` gives, and its tests pass.

## notes

How each field equals the old one. `to_registration` fills `producer_kinds` in the order of `producers`, whose kinds the constructor keeps distinct. A View's `wire_name` is the key of `reg.views`, a dict, so two Views of one name counted once: hence the set. The Producer's schemas were keyed by `__name__` with its `schema_version`, and a Producer that emits nothing was recorded with version 1 whatever its own was; the conditional keeps that. A Trigger's subscription is sorted as before.

The fingerprint is the `__qualname__` of the registered factory, which `_fixed_factory` sets to the name of the body it returns. So a Producer with `state=` is recorded under the name of the body its factory returned, and `state` runs once, in `to_registration`.

`Topology.termination` was `Any`. Every caller in `src` passes a `TerminationPolicy` or nothing, `TopologyBuilder` holds `TerminationPolicy | None`, and substrate-ui's `SessionConfig.termination` has that type.

`msgspec.json.schema` writes a `description` from a Struct's docstring and from a field's `Meta(description=...)`; the record leaves both out. The test uses `Meta`: msgspec's `inspect.py` copies its `description` into the field's JSON schema, and `_json_schema.py` merges that into the field's entry. A docstring would be refused by the commit hook's `strip_comments.py --check`, and `__doc__` set by name by substrate-ui's `scripts/check_names.py`, which reads this repository too and counts `doc` as an abbreviation. The schema of a Struct sits under `$defs` by its name. A field that is itself called `description` is left out of `properties` too, as it is today; changing that would change records.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
