---
id: 320
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 320 — a Route is tested by the run it feeds

## scope

`tests/route/test_routes.py` takes each part from its own module and not from the deprecated paths, lets each Topology run itself, and shows setup, act and result in each test.

## prerequisites

- 112 (changes an import of this file)
- 118 (rewrites `assert_event`, which it calls)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/route/test_routes.py`, as card 112 leaves it
- `src/substrate/route/route.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The three tests stay, with every assertion.

## artifact contract

### Files created

- none

### Files modified

- `tests/route/test_routes.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the kinds a Route listens to, its value read in the same cycle, and a bad input."""

from enum import StrEnum

from msgspec import Struct

from substrate.event.kinds import INJECTION_APPLIED, INPUT_BUILD_FAILED, PRODUCER_STARTED
from substrate.event.lifecycle import ProducerFailed
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.route import Route, Slot
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger
from substrate_testing.assertions import assert_event


class CountReached(Struct, frozen=True):
    n: int


class Echoed(Struct, frozen=True):
    echoed: int


class _TriggerName(StrEnum):
    BAD_BUILD = "bad-build"


async def counter(_input):
    for n in (1, 2, 3):
        yield CountReached(n=n)


async def echo(given):
    yield Echoed(echoed=given["last_n"])


_COUNTER = Producer(counter, (CountReached,))
_ECHO = Producer(echo, (Echoed,))
_LAST_N = Slot(int, name="last_n")


def _counting(trigger, *routes):
    return Topology(
        producers=(_COUNTER, _ECHO),
        initial=(Initial(_COUNTER, None),),
        routes=routes,
        triggers=(trigger,),
    )


async def test_a_trigger_reads_what_a_route_staged_for_the_same_event(tmp_path):
    topology = _counting(
        Trigger(on=CountReached, start=_ECHO, input=lambda context: {"last_n": context[_LAST_N]}),
        Route(on=CountReached, into=_LAST_N, transform=lambda event: event.n, name="stash-n"),
    )

    await topology.run(tmp_path)

    echoed = [
        frame["payload"]["echoed"] for frame in read_record(tmp_path) if frame["kind"] == "Echoed"
    ]
    assert sorted(echoed) == [1, 2, 3]
    assert_event(tmp_path, INJECTION_APPLIED, target_input_slot="last_n")


async def test_an_input_that_cannot_be_recorded_starts_nothing_and_is_recorded(tmp_path):
    topology = _counting(
        Trigger(
            on=CountReached,
            start=_ECHO,
            input=lambda context: object(),
            name=_TriggerName.BAD_BUILD,
        )
    )

    await topology.run(tmp_path)

    assert_event(tmp_path, INPUT_BUILD_FAILED, trigger_id="bad-build")
    started = [
        frame["payload"]["producer"]["kind"]
        for frame in read_record(tmp_path)
        if frame["kind"] == PRODUCER_STARTED
    ]
    assert started == ["counter"]


def test_a_route_listens_to_the_recorded_kinds_of_its_event_types():
    route = Route(on=(CountReached, ProducerFailed), into=_LAST_N, transform=lambda event: 0)

    assert route.kinds == {"CountReached", "substrate.ProducerFailed"}
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/route/test_routes.py`.

### Content assertions

- `sh -c '! grep -nE "\.definition import|runtime\.execution" tests/route/test_routes.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/route` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/route` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/route` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: one function makes both Topologies, and the Topology runs itself.
- 21: the parts a test is about stand in the test, where each was a module constant above it.

## done criteria

The file names no deprecated path.

## notes

`PerEvent()` and `quiescence()` are what a Trigger and a Topology have when they are given nothing, so they are not given. That no `echo` started is asserted by the one Producer that did.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
