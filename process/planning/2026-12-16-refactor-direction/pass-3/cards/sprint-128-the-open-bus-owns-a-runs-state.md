---
id: 128
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 128 — the open Bus owns the state of a run

## scope

`bus/open_bus.py` is created and holds `OpenBus`, the Bus during one run. It owns the sequence counter, the phase, the last event, the staged messages, the counts and the queues, and it runs the append cycle over the Views, Routes and Firings it is given. It knows no Runtime and no Registration. `tests/bus/test_open_bus.py` covers it.

## prerequisites

- 121 (gives a View its kinds and Producers)
- 122, 126, 127 (create `Dispatch`, `RunPhase` and the resolution)
- 124, 125 (create `ProducerStart` and `Firing`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of the Bus–Runtime coupling
- `docs/specs/kernel_spec/v17.md`, "The bus"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/bus/bus.py`
- `src/substrate/bus/dispatch.py`
- `src/substrate/bus/phase.py`
- `src/substrate/bus/resolution.py`
- `src/substrate/producer/start.py`
- `src/substrate/trigger/firing.py`
- `src/substrate/route/route.py`
- `src/substrate/view/view.py`

## signal contract

### Emits

- none — no run uses the new class until card 134

### Consumes

- the files under `context_files`

### Invariants

- The append cycle keeps its order: the event is written, then the Views, then the Routes, then the Triggers, then the control queue, each control event with a cycle of its own.
- A failed append uses no sequence number.
- `submit` from inside the cycle raises `ReentrantAppendError`.

## artifact contract

### Files created

- `src/substrate/bus/open_bus.py`
- `tests/bus/test_open_bus.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/bus/open_bus.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""OpenBus, the Bus during one run: it writes each event and gives it to the parts it reaches."""

from __future__ import annotations

import asyncio
import logging
import time
from collections import Counter, deque
from collections.abc import Iterable
from typing import TYPE_CHECKING, Any

import msgspec

from ..encoding import content_hash
from ..event import Event, ProducerRef
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..event.lifecycle import (
    InjectionApplied,
    InputBuildFailed,
    LifecycleEvent,
    RunFailureReason,
    RunFinalised,
)
from ..producer.start import ProducerStart
from ..utils import describe_error
from .dispatch import Dispatch
from .exceptions import ReentrantAppendError
from .phase import RunPhase
from .resolution import Emission, ExternalEmission, ResolvedEvent, resolve, resolve_lifecycle

if TYPE_CHECKING:
    from ..producer.producer import Producer
    from ..record.record_writer import RecordWriter
    from ..route import Route
    from ..trigger.firing import Firing
    from ..view.view import View

type Message = Emission | ExternalEmission | LifecycleEvent | ProducerStart

_ENDED_KINDS = (PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_CANCELLED)
_LOG = logging.getLogger(__name__)


class OpenBus:
    def __init__(
        self,
        record: RecordWriter,
        *,
        producers: Iterable[Producer[Any, Any]],
        views: Iterable[View[Any]] = (),
        routes: Iterable[Route[Any, Any]] = (),
        firings: Iterable[Firing] = (),
        admission: int,
    ) -> None:
        self._record = record
        self._producers = {str(producer.kind): producer for producer in producers}
        self._views = {str(view.wire_name): view.for_new_run() for view in views}
        self._routes = tuple(routes)
        self._firings = tuple(firings)
        self._view_dispatch = Dispatch(
            self._views.values(), producers_of=lambda view: view.producers
        )
        self._route_dispatch = Dispatch(self._routes)
        self._firing_dispatch = Dispatch(self._firings)
        self._inbox: asyncio.Queue[Message] = asyncio.Queue()
        self._credits = asyncio.Semaphore(admission)
        self._control: deque[LifecycleEvent | ProducerStart] = deque()
        self._starts: list[ProducerStart] = []
        self._staged: dict[str, Any] = {route.into.wire_name: None for route in self._routes}
        self._counts: Counter[str] = Counter()
        self._next_seq = 0
        self._running = 0
        self._is_in_cycle = False
        self._phase = RunPhase.RUNNING
        self._last_event: Event | None = None

    @property
    def phase(self) -> RunPhase:
        return self._phase

    @property
    def last_event(self) -> Event | None:
        return self._last_event

    @property
    def running(self) -> int:
        return self._running

    @property
    def started(self) -> int:
        return self._counts[PRODUCER_STARTED]

    @property
    def ended(self) -> int:
        return sum(self._counts[kind] for kind in _ENDED_KINDS)

    @property
    def is_quiescent(self) -> bool:
        return self._running == 0 and self._inbox.empty() and not self._control

    def count(self, kind: str) -> int:
        return self._counts[kind]

    def statistics(self) -> dict[str, int]:
        return {
            "at_seq": self._next_seq - 1,
            "admission_depth": self._inbox.qsize(),
            "control_queue_depth": len(self._control),
            "started_total": self.started,
            "ended_total": self.ended,
            "quarantined_count": sum(firing.is_quarantined for firing in self._firings),
        }

    async def submit(self, producer: ProducerRef, emitted: object) -> None:
        if self._is_in_cycle:
            raise ReentrantAppendError(
                "submit() reached synchronously from inside the append cycle"
            )
        await self._credits.acquire()
        self._inbox.put_nowait(Emission(producer, emitted))

    def put(self, message: LifecycleEvent | ExternalEmission | ProducerStart) -> None:
        self._inbox.put_nowait(message)

    async def next_batch(self) -> list[Message]:
        batch = [await self._inbox.get()]
        while not self._inbox.empty():
            batch.append(self._inbox.get_nowait())
        for message in batch:
            if isinstance(message, Emission):
                self._credits.release()
        return batch

    def take_starts(self) -> list[ProducerStart]:
        starts, self._starts = self._starts, []
        self._running += len(starts)
        return starts

    def restore(self, recorded: Iterable[Event], counts: Counter[str]) -> None:
        for event in recorded:
            self._next_seq = event.seq + 1
            for view in self._view_dispatch.parts_reached_by(event):
                view.update(event)
        self._counts = counts

    def process(self, message: Message) -> None:
        if self._phase.is_terminal:
            return
        self._is_in_cycle = True
        try:
            self._run_cycle(message)
        finally:
            self._is_in_cycle = False
        while self._control:
            self.process(self._control.popleft())

    def finish(self, phase: RunPhase) -> None:
        if self._phase is RunPhase.RUNNING:
            self._phase = phase

    def mark_failed(self) -> None:
        self._phase = RunPhase.FAILED

    def fail(self, finalised: RunFinalised) -> None:
        self.mark_failed()
        try:
            self._write(resolve_lifecycle(finalised))
        except Exception as exc:  # noqa: BLE001 — the run has failed already; a record that takes no more events is logged
            _LOG.warning("the end of a failed run was not recorded: %s", describe_error(exc))

    def _run_cycle(self, message: Message) -> None:
        if isinstance(message, ProducerStart):
            event = self._append(resolve_lifecycle(message.fired))
            self._starts.append(message)
        else:
            event = self._append(resolve(self._producers, self._record, message))
        if event.kind in _ENDED_KINDS:
            self._running = max(0, self._running - 1)
        self._update_views(event)
        if self._phase.is_terminal:
            return
        self._stage_routes(event)
        self._answer_triggers(event)

    def _write(self, resolved: ResolvedEvent) -> Event:
        event = resolved.recorded_event(self._next_seq, time.time())
        self._record.append(event)
        self._next_seq += 1
        return event

    def _append(self, resolved: ResolvedEvent) -> Event:
        event = msgspec.structs.replace(self._write(resolved), payload=resolved.live_payload)
        self._counts[event.kind] += 1
        self._last_event = event
        return event

    def _update_views(self, event: Event) -> None:
        for view in self._view_dispatch.parts_reached_by(event):
            try:
                view.update(event)
            except Exception as exc:  # noqa: BLE001 — a View that raises ends the run, and the last event says which
                self._end_on_view_failure(view, event.seq, exc)
                return

    def _end_on_view_failure(self, view: View[Any], seq: int, exc: Exception) -> None:
        self._append(
            resolve_lifecycle(
                RunFinalised(
                    reason=RunFailureReason.VIEW_FAILURE,
                    view=view.wire_name,
                    seq=seq,
                    error=describe_error(exc),
                )
            )
        )
        self._control.clear()
        self.mark_failed()

    def _stage_routes(self, event: Event) -> None:
        for route in self._route_dispatch.parts_reached_by(event):
            try:
                message = route.transform(msgspec.convert(event.payload, route.event_types[0]))
            except Exception as exc:  # noqa: BLE001 — a transform that raises is recorded and the run goes on
                self._control.append(
                    InputBuildFailed(route_id=route.id, firing_key=None, error=describe_error(exc))
                )
                continue
            slot = route.into.wire_name
            self._staged[slot] = message
            self._control.append(
                InjectionApplied(
                    route_id=route.id,
                    target_input_slot=slot,
                    message_sha256=content_hash(message),
                )
            )

    def _answer_triggers(self, event: Event) -> None:
        for firing in self._firing_dispatch.parts_reached_by(event):
            answer = firing.answer(event, self._views, self._staged)
            if answer is not None:
                self._control.append(answer)
```

**`tests/bus/test_open_bus.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the Bus during one run: the order it writes in, its phase, and what it counts."""

from collections import Counter

import pytest
from msgspec import Struct

from substrate.bus.exceptions import ReentrantAppendError
from substrate.bus.open_bus import OpenBus
from substrate.bus.phase import RunPhase
from substrate.bus.resolution import Emission
from substrate.event import Event, ProducerRef
from substrate.event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_COMPLETED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    TRIGGER_FIRED,
)
from substrate.event.lifecycle import ProducerCompleted, ProducerStarted
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.record.record_writer import RecordWriter
from substrate.route import Route, Slot
from substrate.trigger import Trigger
from substrate.trigger.firing import Firing
from substrate.view.standard import kind_count
from substrate.view.view import View, ViewName


class Draft(Struct, frozen=True):
    words: int


async def writer(_input):
    yield Draft(words=1)


async def judge(_words):
    yield None


_WRITER = Producer(writer, (Draft,))
_JUDGE = Producer(judge, ())
_LATEST = Slot(int, name="latest")
_INSTANCE = ProducerRef(kind="writer", instance="01W")


@pytest.fixture
def record(tmp_path):
    record_writer = RecordWriter(tmp_path)
    yield record_writer
    record_writer.close()


def _open(record, *, views=(), routes=(), triggers=()):
    return OpenBus(
        record,
        producers=(_WRITER, _JUDGE),
        views=views,
        routes=routes,
        firings=[Firing(t, record, budget_us=10**9, hysteresis_k=3) for t in triggers],
        admission=8,
    )


def _kinds(tmp_path):
    return [frame["kind"] for frame in read_record(tmp_path)]


def _doubling(transform):
    return Route(on=Draft, into=_LATEST, transform=transform)


def test_a_trigger_reads_the_view_and_the_route_of_the_same_event(record, tmp_path):
    drafts = kind_count(Draft)
    trigger = Trigger(
        on=Draft, start=_JUDGE, input=lambda context: [context[drafts], context[_LATEST]]
    )
    bus = _open(
        record,
        views=(drafts,),
        routes=(_doubling(lambda draft: draft.words * 2),),
        triggers=(trigger,),
    )

    bus.process(Emission(_INSTANCE, Draft(words=3)))

    assert [start.input for start in bus.take_starts()] == [[1, 6]]
    assert _kinds(tmp_path) == ["Draft", INJECTION_APPLIED, TRIGGER_FIRED]
    assert [frame["seq"] for frame in read_record(tmp_path)] == [0, 1, 2]


def test_a_view_that_raises_ends_the_run(record, tmp_path):
    def explode(_state, _event):
        raise RuntimeError("no room")

    broken = View(ViewName("broken"), list, tuple, on=Draft, fold=explode)
    bus = _open(record, views=(broken,), triggers=(Trigger(Draft, _JUDGE, lambda c: None),))

    bus.process(Emission(_INSTANCE, Draft(words=3)))
    bus.process(Emission(_INSTANCE, Draft(words=4)))

    assert bus.phase is RunPhase.FAILED
    assert bus.take_starts() == []
    assert _kinds(tmp_path) == ["Draft", RUN_FINALISED]


def test_a_route_that_raises_is_recorded_and_the_run_goes_on(record, tmp_path):
    bus = _open(record, routes=(_doubling(lambda draft: draft.missing),))

    bus.process(Emission(_INSTANCE, Draft(words=3)))

    assert bus.phase is RunPhase.RUNNING
    assert _kinds(tmp_path) == ["Draft", INPUT_BUILD_FAILED]


def test_the_bus_counts_the_producers_that_run(record):
    bus = _open(record, triggers=(Trigger(Draft, _JUDGE, lambda context: None),))
    bus.process(Emission(_INSTANCE, Draft(words=3)))

    (start,) = bus.take_starts()
    bus.process(ProducerStarted(producer=start.producer))
    running = bus.running
    bus.process(ProducerCompleted(producer=start.producer))

    assert running == 1
    assert (bus.running, bus.started, bus.ended) == (0, 1, 1)
    assert bus.count(PRODUCER_STARTED) == bus.count(PRODUCER_COMPLETED) == 1
    assert bus.is_quiescent


async def test_a_batch_holds_everything_that_waits_in_order(record):
    bus = _open(record)
    await bus.submit(_INSTANCE, Draft(words=1))
    bus.put(ProducerCompleted(producer=_INSTANCE))

    batch = await bus.next_batch()

    assert batch == [
        Emission(_INSTANCE, Draft(words=1)),
        ProducerCompleted(producer=_INSTANCE),
    ]


def test_a_submit_from_inside_the_cycle_is_refused(record):
    refused = []

    def submit_again(context):
        with pytest.raises(ReentrantAppendError) as caught:
            bus.submit(_INSTANCE, context.event).send(None)
        refused.append(caught)
        return False

    bus = _open(record, triggers=(Trigger(Draft, _JUDGE, lambda c: None, when=submit_again),))

    bus.process(Emission(_INSTANCE, Draft(words=3)))

    assert len(refused) == 1


def test_a_restored_bus_goes_on_where_the_record_ends(record, tmp_path):
    drafts = kind_count(Draft)
    trigger = Trigger(on=Draft, start=_JUDGE, input=lambda context: context[drafts])
    earlier = Event(
        seq=6, kind="Draft", schema="Draft@1", producer=_INSTANCE, t=0.0, payload={"words": 1}
    )
    bus = _open(record, views=(drafts,), triggers=(trigger,))

    bus.restore([earlier], Counter({"Draft": 1}))
    bus.process(Emission(_INSTANCE, Draft(words=2)))

    assert [start.input for start in bus.take_starts()] == [2]
    assert bus.count("Draft") == 2
    assert bus.last_event is not None
    assert bus.last_event.seq == 8
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 126 leaves it. Old:

```
    exceptions.py
    phase.py
```

New:

```
    exceptions.py
    open_bus.py
    phase.py
```

### Content assertions

- `sh -c '! grep -nE "Runtime|Registration|Subscription" src/substrate/bus/open_bus.py'`
- `test -s tests/bus/test_open_bus.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/open_bus.py tests/bus/test_open_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select SLF001,FBT001 src/substrate/bus/open_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/open_bus.py tests/bus/test_open_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the class yet.

## rules

- 11: the append cycle, the queues and the counts are behind `process`, `submit`, `put` and `next_batch`.
- 14: each step of the cycle is a named function.
- 15: the state that fourteen reads and writes of the Runtime's private fields kept is in one object, which only its own methods change.
- 16: the numbers of started and ended Producers are read from the counts of their events, and no longer kept beside them.
- 19: a failure of the last write is logged, where it was dropped.
- 20: one writer; the Producers send it messages.

## done criteria

`OpenBus` runs the append cycle and holds the phase and the last event of a run.

## notes

**Two classes.** The Bus a Topology declares is shared by every run of it, so what one run changes cannot be in it. `OpenBus` is that part; card 137 writes the declared `Bus`.

**What differs from the old class, and is in no record.** A pause no longer hides a View failure in the event that records the pause. `last_event` was kept in two fields that always held the same event.

**A start waits in the same queue as the control events**, so its `TriggerFired` is written where it was, and its Producer is handed out after the cycle, as before. A start whose own `TriggerFired` makes a View raise is handed out too, as today; the run has failed by then, so its task is cancelled and nothing more is recorded.

**The staged messages have a key for every Slot a Route of the run fills**, with `None` until the Route stages one. A context reads `None` from such a Slot, as it did when the key was missing; card 151 uses the keys to tell a declared Slot from an unknown one.

`restore` lets a View that raises raise: the run then fails as a kernel error, as today. The restored event has `seq` 6, so the next is 7 and its `TriggerFired` 8.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
