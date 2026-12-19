---
id: 149
status: pending
phase: 3
pass_kind: functional
---

# Sprint 149 — an outside event comes from an input Producer

## scope

`producer/input_producer.py` is created and holds `input_producer(*emits)`, which gives a Producer that yields the event it is started with. An event from outside a run is then the input of that Producer: checked against what the Topology declares, recorded with the Producer that gave it, and seen by Triggers like any other. `tests/producer/test_input_producer.py` covers it.

## prerequisites

- 061 (creates `producer/producer.py`)
- 129 (adds a line to the form's tree)
- 134 (starts a Producer from outside a run)
- 148 (resumes a Topology with a Producer)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of outside events
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/external_event.py`
- `src/substrate/producer/producer.py`
- `src/substrate/producer/start.py`
- `src/substrate/topology/runtime.py`

## signal contract

### Emits

- `substrate.TriggerFired` with `trigger_id` `__initial__`, `substrate.ProducerStarted` and `substrate.ProducerCompleted` around each outside event; all are in the vocabulary

### Consumes

- the files under `context_files`

### Invariants

- `ExternalEvent`, `inject_event`, `resume(resume_event=...)` and `append_at_rest` keep working.

## artifact contract

### Files created

- `src/substrate/producer/input_producer.py`
- `tests/producer/test_input_producer.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/producer/input_producer.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`input_producer`, the Producer through which an event from outside a run reaches its Bus."""

from __future__ import annotations

from collections.abc import AsyncIterator
from enum import StrEnum

from msgspec import Struct

from ..utils import kebab
from .producer import Producer


async def _input[Out](event: Out) -> AsyncIterator[Out]:
    yield event


def input_producer[Out: Struct](
    *emits: type[Out], name: StrEnum | None = None
) -> Producer[Out, Out]:
    return Producer(
        _input,
        emits,
        key="-".join(kebab(event_type.__name__) for event_type in emits),
        deterministic=True,
        name=name,
    )
```

**`tests/producer/test_input_producer.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that an event from outside a run is recorded and checked as a Producer's event."""

import asyncio
from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    TERMINATION_MATCHED,
)
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.recipes import pause_await_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger


class Message(Struct, frozen=True):
    text: str


class Stray(Struct, frozen=True):
    text: str


class Reply(Struct, frozen=True):
    text: str


class _Name(StrEnum):
    OPERATOR = "operator"


async def wait(_input):
    await asyncio.sleep(0.1)
    return
    yield


async def reply(message):
    yield Reply(text=message.text.upper())


_WAITER = Producer(wait, ())
_REPLIER = Producer(reply, (Reply,))
_MESSAGES = input_producer(Message)
_CHAT = Topology(
    producers=(_WAITER, _REPLIER, _MESSAGES),
    triggers=(Trigger(on=Message, start=_REPLIER, input=lambda context: context.event),),
    initial=(Initial(_WAITER, None),),
)


async def _run_and_send(root, *events):
    runtime = Runtime(root)

    async def send():
        while not runtime.is_running():
            await asyncio.sleep(0)
        for event in events:
            runtime.start_producer(Initial(_MESSAGES, event))

    result, _ = await asyncio.gather(runtime.run(_CHAT), send())
    assert result.status == "finalised"
    return list(read_record(root))


async def test_outside_events_are_recorded_in_order_and_fire_triggers(tmp_path):
    frames = await _run_and_send(tmp_path, Message(text="one"), Message(text="two"))

    messages = [frame for frame in frames if frame["kind"] == "Message"]
    assert [frame["payload"]["text"] for frame in messages] == ["one", "two"]
    assert {frame["producer"]["kind"] for frame in messages} == {"input-message"}
    replies = {frame["payload"]["text"] for frame in frames if frame["kind"] == "Reply"}
    assert replies == {"ONE", "TWO"}


async def test_an_outside_event_that_is_not_declared_is_recorded_as_invalid(tmp_path):
    frames = await _run_and_send(tmp_path, Stray(text="one"))

    (invalid,) = [frame for frame in frames if frame["kind"] == PRODUCER_EMITTED_INVALID]
    assert invalid["payload"]["reason"] == "unknown_kind"
    assert "Stray" not in {frame["kind"] for frame in frames}


def _awaits_a_reply(context):
    return context.counts(PRODUCER_COMPLETED) >= 1 and context.counts("Reply") == 0


async def test_an_event_nothing_answers_is_recorded_and_the_run_is_paused_again(tmp_path):
    listening = Topology(
        producers=(_WAITER, _MESSAGES),
        initial=(Initial(_WAITER, None),),
        termination=pause_await_input(_awaits_a_reply, "Reply"),
    )
    await listening.run(tmp_path, persistent=True)

    resumed = await listening.resume(tmp_path, Initial(_MESSAGES, Message(text="noted")))

    assert resumed.status == "paused"
    event, pause = list(read_record(tmp_path))[-2:]
    assert (event["kind"], event["payload"]) == ("Message", {"text": "noted"})
    assert pause["kind"] == TERMINATION_MATCHED


@pytest.mark.parametrize(
    ("producer", "kind"),
    [
        (input_producer(Message), "input-message"),
        (input_producer(Message, Reply), "input-message-reply"),
        (input_producer(Message, name=_Name.OPERATOR), "operator"),
    ],
)
def test_an_input_producer_is_named_for_its_events_unless_a_name_is_given(producer, kind):
    assert producer.kind == kind
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
    failure.py
    producer.py
    start.py
```

New:

```
    failure.py
    input_producer.py
    producer.py
    start.py
```

### Content assertions

- `test -s src/substrate/producer/input_producer.py`
- `test -s tests/producer/test_input_producer.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/input_producer.py tests/producer/test_input_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/input_producer.py tests/producer/test_input_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_input_producer.py tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- For each event sent: `substrate.TriggerFired` with `factory` `input-message` and the event as its `resolved_input`, `substrate.ProducerStarted`, `Message` with `producer.kind` `input-message`, `substrate.ProducerCompleted`.

## rules

- 11: what may come from outside is in the Producer's `emits`, like what may come from any other.
- 12: an ordinary `Producer` does it; no class is added.
- 13: the outside interface is fitted to the Producer's by one small body.
- 21: the tests send events into a run and read its record.

## done criteria

An event from outside can enter a run, live or paused, as the event of a declared Producer. The old forms work beside it until pass 6.

## notes

This is comment 11: "It should be a standard producer kind."

**What replaces what.**

| Old | New |
| --- | --- |
| `Topology(external=(Message,))` | `input_producer(Message)` among the Producers |
| `runtime.inject_event(message)` | `runtime.start_producer(Initial(messages, message))` |
| `Runtime(root, persistent=True).resume(topology, resume_event=message)` | `topology.resume(root, Initial(messages, message))` |
| `append_at_rest(root, message)` | the same `resume`: the run writes the event and, when nothing answers it, its policy pauses it again |

**The last row** holds for a paused run, and the new test shows it with a policy that pauses on counts alone. After a `RunFinalised`, both forms open the next run and write the event; `append_at_rest` then writes a pause whatever the policy, and a resumed run ends as its policy decides, which may be a `RunFinalised`.

`RecordNotAtRestError` has no counterpart, because a resumed run takes the record's lock and goes on from its last frame.

**A record gains three frames** for each outside event, the start and the end of its Producer. No committed record uses the new form yet.

`Producer`'s type parameter is `Out` for both sides, because the input of this Producer is its event. The body's name is `_input`, whose underscore the kind drops.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and one line of the form, one concept.
