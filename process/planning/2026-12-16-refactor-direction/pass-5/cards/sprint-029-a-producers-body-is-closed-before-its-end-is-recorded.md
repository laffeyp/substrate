---
id: 029
status: pending
phase: 5
pass_kind: functional
---

# Sprint 029 — a Producer's body is closed before its end is recorded

*Committed in substrate.*

## scope

The supervisor closes the body of a Producer when it stops taking events from it, whatever made it stop. A body that is cancelled while one of its events waits for admission runs its `finally` at once, and not when the garbage collector comes to it.

## prerequisites

- none; it is built before 388, whose `tool` Producer rests on it

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/supervisor.py`
- `src/substrate/producer/producer.py`, the Protocol `Body`
- `tests/runtime/test_cancel_producer.py`

## signal contract

### Emits

- none; no event of the record changes

### Consumes

- the files under `context_files`

### Invariants

- A body that ends by itself, fails, or is cancelled while it waits for something of its own has closed already, and nothing changes for it.
- A body that is an iterator and no generator has nothing to close, and runs as before.
- The events of a run, and the order in which they are recorded, stay.

## artifact contract

### Files created

- `tests/producer/test_supervisor.py`

### Files modified

- `src/substrate/producer/supervisor.py`

### Edits

1. **`src/substrate/producer/supervisor.py`**, the imports. Old:

```python
from collections.abc import AsyncIterable, Iterable, Mapping
from dataclasses import dataclass
```

New:

```python
from collections.abc import AsyncGenerator, AsyncIterable, Iterable, Mapping
from contextlib import AbstractAsyncContextManager, aclosing, nullcontext
from dataclasses import dataclass
```

In `ProducerSupervisor._run`. Old:

```python
                emissions = self._bodies[producer.kind](given)
                await self._submit_all(producer, emissions, budget.event_counts or {})
```

New:

```python
                emissions = self._bodies[producer.kind](given)
                async with _closing(emissions):
                    await self._submit_all(producer, emissions, budget.event_counts or {})
```

Above `def _subject_of`, new:

```python
def _closing(emissions: AsyncIterable[object]) -> AbstractAsyncContextManager[object]:
    return aclosing(emissions) if isinstance(emissions, AsyncGenerator) else nullcontext()


```

2. **`tests/producer/test_supervisor.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what becomes of a Producer's body when the run stops taking its events."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate import Initial, Producer, Runtime, Topology, Trigger, read_record
from substrate.event.lifecycle import ProducerCancelled


class Tick(Struct, frozen=True):
    number: int


class Looked(Struct, frozen=True):
    closings: int


async def _look(closings: int) -> AsyncIterator[Looked]:
    yield Looked(closings)


@pytest.mark.asyncio
async def test_a_body_cancelled_while_its_event_waits_is_closed_before_its_end_is_recorded(
    tmp_path: Path,
) -> None:
    given: list[int] = []
    closed: list[int] = []

    async def flood(_given: object) -> AsyncIterator[Tick]:
        try:
            while True:
                given.append(len(given))
                yield Tick(given[-1])
        finally:
            closed.append(given[-1])

    flooding = Producer(flood, (Tick,))
    looking = Producer(_look, (Looked,))
    topology = Topology(
        producers=(flooding, looking),
        triggers=(Trigger(on=ProducerCancelled, start=looking, input=lambda _: len(closed)),),
        initial=(Initial(flooding, None),),
    )
    runtime = Runtime(tmp_path, admission=1)

    running = asyncio.create_task(runtime.run(topology))
    async with asyncio.timeout(10):
        while not given:
            await asyncio.sleep(0)
        runtime.cancel_producer(next(iter(runtime.live_instances())))
        await running

    looks = [event["payload"] for event in read_record(tmp_path) if event["kind"] == "Looked"]
    assert looks == [{"closings": 1}]
```

### Content assertions

- The test fails on the module as it was. This runs after edit 2 and before edit 1: `sh -c '! uv run --locked --extra dev --python 3.12 pytest tests/producer/test_supervisor.py -q'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/supervisor.py tests/producer/test_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/supervisor.py tests/producer/test_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/producer tests/runtime tests/bus tests/topology tests/termination` returns 0

## observation contract

The test cancels a Producer whose body never waits, so that the cancel can reach it only while an event waits for admission. Another Producer answers the recorded end and says whether the body had closed by then.

## rules

- 12: `contextlib.aclosing` closes a generator; nothing is written for it.
- 20: the supervisor owns the body it starts, and ends it when it stops reading it.

## done criteria

No body outlives its Producer's end on the record.

## notes

A Producer whose events wait for admission needs more than 1,024 unread events, the default, so ordinary output does not come here. Card 388 makes the case matter: the session's tools yield their output through the Producer now, and a `bash` that floods the record must still die with its cancel, as it does today.

The closing runs inside the wall-clock Budget, and before the event that ends the Producer is put on the record.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
