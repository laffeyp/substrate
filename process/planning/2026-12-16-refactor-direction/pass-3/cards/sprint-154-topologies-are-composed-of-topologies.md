---
id: 154
status: pending
phase: 3
pass_kind: functional
---

# Sprint 154 — a Topology is composed of Topologies

## scope

`Topology(includes=(a, b), ...)` takes the Producers, Views, Triggers, Routes and external types of other Topologies beside its own; their initial Producers, policy and baseline stay behind. `topology.namespaced(member)` gives a Topology for another to include: the same Producers, Views, Triggers and Routes, and every reference between them, under one namespace, without the initial Producers, the policy and the baseline. `tests/topology/test_composition.py` covers both, and runs a Topology made of two copies of another.

## prerequisites

- 121 (gives a View its `sources`)
- 151, 152 (let a namespaced Trigger read its own parts)
- 153 (allows a Topology without an initial Producer)
- 148 (gives a Topology its `run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row "Topologies composing with Topologies"
- `src/substrate/topology/topology.py`
- `src/substrate/view/view.py`
- `src/substrate/route/route.py`
- `src/substrate/trigger/trigger.py`
- `src/substrate/examples/fanout_review.py`, how a Topology is composed today

## signal contract

### Emits

- none — no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- A Topology without `includes` is the same as before.
- `Fragment` and `as_fragment` keep working.

## artifact contract

### Files created

- `tests/topology/test_composition.py`

### Files modified

- `src/substrate/topology/topology.py`

### Edits

**`src/substrate/topology/topology.py`**, the import of the dataclass functions. Old:

```python
from dataclasses import dataclass as _dc, field as _field, replace as _replace
```

New:

```python
from dataclasses import InitVar, dataclass as _dc, field as _field, replace as _replace
```

**`src/substrate/topology/topology.py`**, the last fields and the beginning of `__post_init__`, as card 138 leaves them. Old:

```python
    external: tuple[type[Any], ...] = ()
    bus: Bus = _field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        kinds = [p.kind for p in self.producers]
```

New:

```python
    external: tuple[type[Any], ...] = ()
    includes: InitVar[tuple[Topology, ...]] = ()
    bus: Bus = _field(init=False, repr=False, compare=False)

    def __post_init__(self, includes: tuple[Topology, ...]) -> None:
        for parts in ("producers", "views", "triggers", "routes", "external"):
            included = [part for topology in includes for part in getattr(topology, parts)]
            object.__setattr__(self, parts, (*getattr(self, parts), *included))
        kinds = [p.kind for p in self.producers]
```

**`src/substrate/topology/topology.py`**, before `as_fragment`. Old:

```python
    def as_fragment(self) -> Fragment:
```

New:

```python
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
```

**`src/substrate/topology/topology.py`**, the first function after the class `Topology`, as card 132 leaves it. Old:

```python
def _describe_trigger(trigger: _Trigger[Any, Any]) -> TriggerManifest:
```

New:

```python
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
```

**`tests/topology/test_composition.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a Topology made of other Topologies, and the namespace that keeps two copies apart."""

from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.route import Route, Slot
from substrate.termination.recipes import finalise_on
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, Trigger
from substrate.view.standard import kind_count, producer_buffer


class Brief(Struct, frozen=True):
    topic: str


class Draft(Struct, frozen=True):
    text: str


class Verdict(Struct, frozen=True):
    text: str


class Side(StrEnum):
    LEFT = "left"
    RIGHT = "right"


async def brief(topic):
    yield Brief(topic=topic)


async def write(topic):
    yield Draft(text=topic)


async def judge(seen):
    yield Verdict(text=f"{seen['briefs']} {seen['topic']} {seen['drafts']}")


_BRIEFER = Producer(brief, (Brief,))
_WRITER = Producer(write, (Draft,))
_JUDGE = Producer(judge, (Verdict,))
_BRIEFS = kind_count(Brief)
_OWN_DRAFTS = producer_buffer(_WRITER)
_TOPIC = Slot(str, name="topic")
_PANEL = Topology(
    producers=(_WRITER, _JUDGE),
    views=(_BRIEFS, _OWN_DRAFTS),
    triggers=(
        Trigger(on=Brief, start=_WRITER, input=lambda context: context.event.topic),
        Trigger(
            on=Draft,
            start=_JUDGE,
            when=lambda context: len(context[_OWN_DRAFTS]) == 1,
            input=lambda context: {
                "briefs": context[_BRIEFS],
                "topic": context[_TOPIC],
                "drafts": len(context[_OWN_DRAFTS]),
            },
            policy=Once(),
        ),
    ),
    routes=(Route(on=Brief, into=_TOPIC, transform=lambda event: event.topic),),
)


def _briefed(*panels):
    return Topology(producers=(_BRIEFER,), initial=(Initial(_BRIEFER, "tides"),), includes=panels)


def test_a_topology_has_the_parts_of_those_it_includes():
    whole = _briefed(_PANEL)

    assert whole.producers == (_BRIEFER, _WRITER, _JUDGE)
    assert whole.triggers == whole.bus.triggers == _PANEL.triggers
    assert (whole.views, whole.routes) == (_PANEL.views, _PANEL.routes)


def test_an_included_topology_leaves_its_initial_producer_behind():
    running = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "alone"),))

    assert _briefed(running).initial == (Initial(_BRIEFER, "tides"),)


def test_two_copies_without_a_namespace_are_refused():
    with pytest.raises(ValueError, match="two Producers derive one kind"):
        _briefed(_PANEL, _PANEL)


def test_a_namespace_is_put_before_every_name_once():
    left = _PANEL.namespaced(Side.LEFT)

    assert [producer.kind for producer in left.producers] == ["left-write", "left-judge"]
    assert [view.wire_name for view in left.views] == [
        "left-kind-count-brief",
        "left-producer-buffer-write",
    ]
    assert left.views[1].producers == {"left-write"}
    assert [trigger.id for trigger in left.triggers] == [
        "left-write-on-brief",
        "left-judge-on-draft",
    ]
    assert [route.id for route in left.routes] == ["left-topic-on-brief"]


def test_a_namespaced_topology_is_a_part_without_a_start_or_an_end():
    running = Topology(
        producers=(_WRITER,),
        initial=(Initial(_WRITER, "alone"),),
        termination=finalise_on("Draft"),
        baseline={"seed": 3},
    )

    left = running.namespaced(Side.LEFT)

    assert (left.initial, left.termination, left.baseline) == ((), None, {})


async def test_a_copy_reads_its_own_empty_slot_and_not_the_one_outside(tmp_path):
    asks_at_once = Trigger(
        on=Brief,
        start=_JUDGE,
        input=lambda context: {"briefs": 1, "topic": context[_TOPIC], "drafts": 0},
    )
    late = Route(on=Verdict, into=_TOPIC, transform=lambda event: event.text)
    copy = Topology(producers=(_JUDGE,), triggers=(asks_at_once,), routes=(late,))
    whole = Topology(
        producers=(_BRIEFER,),
        initial=(Initial(_BRIEFER, "tides"),),
        routes=_PANEL.routes,
        includes=(copy.namespaced(Side.LEFT),),
    )

    await whole.run(tmp_path)

    verdicts = [frame["payload"] for frame in read_record(tmp_path) if frame["kind"] == "Verdict"]
    assert verdicts == [{"text": "1 None 0"}]


async def test_two_namespaced_copies_run_side_by_side(tmp_path):
    whole = _briefed(_PANEL.namespaced(Side.LEFT), _PANEL.namespaced(Side.RIGHT))

    result = await whole.run(tmp_path)

    assert result.status == "finalised"
    verdicts = {
        frame["producer"]["kind"]: frame["payload"]["text"]
        for frame in read_record(tmp_path)
        if frame["kind"] == "Verdict"
    }
    assert verdicts == {"left-judge": "1 tides 1", "right-judge": "1 tides 1"}
```

### Content assertions

- `sh -c 'test "$(grep -c "def namespaced(self, member: _Enum)" src/substrate/topology/topology.py)" -eq 2'`
- `test -s tests/topology/test_composition.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py tests/topology/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py tests/topology/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/examples tests/topologies tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- In the record of the last test: two `substrate.TriggerFired` with `trigger_id` `left-write-on-brief` and `right-write-on-brief`, and one `Verdict` from each judge.

## rules

- 11: a Topology is composed through one argument, and who composes it names no part of it.
- 12: `dataclasses.replace` and `InitVar` do the work; the checks for two parts of one name are those the constructor has.
- 16: what is included is not kept beside the parts it gave.
- 21: the tests compose Topologies, read their parts and run one.

## done criteria

A Topology takes the place of a `Fragment` in both its uses: composing, and giving a copy a namespace.

## notes

This is the second half of comment 4.

**What replaces what.**

| Old | New |
| --- | --- |
| `panel = inner.as_fragment()`, then each tuple joined by hand | `Topology(includes=(inner,), ...)` |
| `Fragment(producers=..., triggers=...)` | `Topology(producers=..., triggers=...)` |
| `fragment.namespaced(Side.LEFT)` | `topology.namespaced(Side.LEFT)` |

**Event kinds have no namespace.** Two copies emit the same kinds, so a Trigger of one copy also sees the other's events. The test's judge therefore reads the drafts of its own writer through a View on that Producer, whose source is renamed with it. Technical spec §16 says the namespace prefixes "kinds/View names", by which it means the Producer kinds.

**What is namespaced has no policy and no initial Producers.** Technical spec §16 puts `namespaced` on the Fragment, "no termination, no initials". A policy could not follow the new names: `completed(judge)` holds the Producer `judge` in a closure and would never see `left-judge` complete. `includes` leaves the same three out, so nothing is lost when a copy is included, and a copy by itself is a part that `validate()` refuses to run.

**`namespaced` gives a `Topology`**, also for a class that extends it, because such a class has a constructor of its own (direction 21). An included part takes the namespace once, when it is named; a second `namespaced` replaces the first, as `Fragment`'s does.

An `InitVar` with a default is left out by `dataclasses.replace`, so a Topology that is copied with a change does not take its included parts twice.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
