---
id: 129
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 129 — the supervisor of a run's Producers is in `producer/` and reads Producers

## scope

`producer/supervisor.py` is created and holds `ProducerSupervisor`, which owns the task of every Producer instance of a run: it starts them, holds each to its Budget, and cancels them. It reads the Producers and the bodies of the run, not a `Registration`. The error it raises over a cap moves to `producer/exceptions.py` as `EventCapExceededError`. The old module stays until nothing uses it.

## prerequisites

- 062 (changes `producer/exceptions.py`)
- 069 (puts `Budget` and `Cap` in `producer/producer.py`)
- 124 (creates `producer/start.py`)
- 128 (creates `OpenBus`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, "The rest of `runtime/`"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/producer_supervisor.py`
- `src/substrate/runtime/exceptions.py`
- `src/substrate/producer/exceptions.py`
- `src/substrate/producer/producer.py`
- `src/substrate/producer/start.py`
- `src/substrate/bus/open_bus.py`

## signal contract

### Emits

- none — no run uses the new class until card 134

### Consumes

- the files under `context_files`

### Invariants

- An instance cancelled before it began still records `ProducerStarted` and `ProducerCancelled`.
- The `budget_exceeded` block keeps its axis, limit and reason.

## artifact contract

### Files created

- `src/substrate/producer/supervisor.py`

### Files modified

- `src/substrate/producer/exceptions.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/producer/supervisor.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""ProducerSupervisor, which owns the tasks of a run's Producers, their Budgets and their ends."""

from __future__ import annotations

import asyncio
from collections import Counter
from collections.abc import AsyncIterable, Iterable, Mapping
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING, Any

from msgspec import UNSET
from msgspec.structs import asdict

from ..event import Event, ProducerRef
from ..event.lifecycle import (
    ProducerCancelled,
    ProducerCompleted,
    ProducerFailed,
    ProducerStarted,
    TerminationMatched,
)
from ..termination.policy import Decision
from ..utils import describe_error
from .exceptions import EventCapExceededError
from .producer import Body, Budget, Cap, Producer
from .start import ProducerStart

if TYPE_CHECKING:
    from ..bus.open_bus import OpenBus

BUDGET_EXCEEDED_AXIS_WALL_SECONDS = "wall_seconds"
BUDGET_EXCEEDED_AXIS_EVENT_COUNTS = "event_counts"
BUDGET_EXCEEDED_ERROR_TAG = "budget_exceeded"


@dataclass
class _Instance:
    producer: ProducerRef
    cancellation: ProducerCancelled
    has_begun: bool = False


class ProducerSupervisor:
    def __init__(
        self,
        producers: Iterable[Producer[Any, Any]],
        bodies: Mapping[str, Body[Any, Any]],
        bus: OpenBus,
    ) -> None:
        self._budgets = {str(p.kind): p.budget or Budget() for p in producers}
        self._bodies = bodies
        self._bus = bus
        self._instances: dict[str, _Instance] = {}
        self._tasks: dict[str, asyncio.Task[None]] = {}

    def live_instances(self) -> dict[str, str]:
        live = list(self._instances.items())
        return {name: instance.producer.kind for name, instance in live}

    def start(self, start: ProducerStart) -> None:
        producer = start.producer
        instance = _Instance(producer, ProducerCancelled(producer=producer))
        task = asyncio.create_task(self._run(instance, start.input))
        self._instances[producer.instance] = instance
        self._tasks[producer.instance] = task
        task.add_done_callback(partial(self._settle, instance))

    def cancel_others(self, event: Event | None, policy_name: str) -> None:
        subject = _subject_of(event) if event is not None else None
        others = [name for name in self._unfinished() if name != subject]
        if not others:
            return
        self._bus.process(
            TerminationMatched(policy=policy_name, decision=Decision.CANCEL_OTHERS.value)
        )
        for name in others:
            self._cancel(name, cause="policy", caller=policy_name)

    def cancel_producer(
        self, instance: str, *, cause: str = "external", caller: str | None = None
    ) -> dict[str, Any] | None:
        if instance not in self._unfinished():
            return None
        producer = self._instances[instance].producer
        self._cancel(instance, cause=cause, caller=caller)
        return asdict(producer)

    async def cancel_all(self) -> None:
        tasks = list(self._tasks.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    def _unfinished(self) -> list[str]:
        return [name for name, task in self._tasks.items() if not task.done()]

    def _cancel(self, name: str, *, cause: str, caller: str | None) -> None:
        instance = self._instances[name]
        instance.cancellation = ProducerCancelled(
            producer=instance.producer,
            cause=cause,
            caller=caller if caller is not None else UNSET,
        )
        self._tasks[name].cancel()

    def _settle(self, instance: _Instance, task: asyncio.Task[None]) -> None:
        if task.cancelled() and not instance.has_begun:
            self._bus.put(ProducerStarted(producer=instance.producer))
            self._bus.put(instance.cancellation)
        del self._instances[instance.producer.instance]
        del self._tasks[instance.producer.instance]

    async def _run(self, instance: _Instance, given: object) -> None:
        producer = instance.producer
        instance.has_begun = True
        self._bus.put(ProducerStarted(producer=producer))
        budget = self._budgets[producer.kind]
        wall_cap = budget.wall_seconds
        wall_timer = asyncio.timeout(float(wall_cap.limit) if wall_cap is not None else None)
        try:
            async with wall_timer:
                emissions = self._bodies[producer.kind](given)
                await self._submit_all(producer, emissions, budget.event_counts or {})
            self._bus.put(ProducerCompleted(producer=producer))
        except asyncio.CancelledError:
            self._bus.put(instance.cancellation)
            raise
        except EventCapExceededError as exc:
            self._bus.put(_over_event_cap(producer, exc))
        except Exception as exc:  # noqa: BLE001 — whatever a Producer's body raises is recorded as its failure
            if wall_cap is not None and isinstance(exc, TimeoutError) and wall_timer.expired():
                self._bus.put(_over_wall_cap(producer, wall_cap))
            else:
                self._bus.put(_failure(producer, exc))

    async def _submit_all(
        self, producer: ProducerRef, emissions: AsyncIterable[object], caps: Mapping[str, Cap]
    ) -> None:
        emitted: Counter[str] = Counter()
        async for emission in emissions:
            kind = type(emission).__name__
            emitted[kind] += 1
            cap = caps.get(kind)
            if cap is not None and emitted[kind] > cap.limit:
                raise EventCapExceededError(kind, cap.limit, cap.reason)
            await self._bus.submit(producer, emission)


def _subject_of(event: Event) -> str | None:
    if event.producer is not None:
        return event.producer.instance
    producer = event.payload.get("producer") if isinstance(event.payload, dict) else None
    return producer.get("instance") if isinstance(producer, dict) else None


def _over_wall_cap(producer: ProducerRef, cap: Cap) -> ProducerFailed:
    return ProducerFailed(
        producer=producer,
        error=BUDGET_EXCEEDED_ERROR_TAG,
        budget_exceeded={
            "axis": BUDGET_EXCEEDED_AXIS_WALL_SECONDS,
            "limit": float(cap.limit),
            "reason": cap.reason,
        },
    )


def _over_event_cap(producer: ProducerRef, exceeded: EventCapExceededError) -> ProducerFailed:
    return ProducerFailed(
        producer=producer,
        error=BUDGET_EXCEEDED_ERROR_TAG,
        budget_exceeded={
            "axis": BUDGET_EXCEEDED_AXIS_EVENT_COUNTS,
            "kind": exceeded.event_kind,
            "limit": exceeded.limit,
            "reason": exceeded.reason,
        },
    )


def _failure(producer: ProducerRef, exc: Exception) -> ProducerFailed:
    inner_run_id = getattr(exc, "inner_run_id", None)
    return ProducerFailed(
        producer=producer,
        error=describe_error(exc),
        inner_run_id=inner_run_id if isinstance(inner_run_id, str) and inner_run_id else UNSET,
    )
```

**`src/substrate/producer/exceptions.py`**, the end of the file, as card 062 leaves it. Old:

```python
InnerRootRequired = InnerRootRequiredError
```

New:

```python
InnerRootRequired = InnerRootRequiredError


class EventCapExceededError(SubstrateError):
    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 124 leaves it. Old:

```
    start.py
  event/
```

New:

```
    start.py
    supervisor.py
  event/
```

### Content assertions

- `sh -c '! grep -nE "Registration|producer_kinds" src/substrate/producer/supervisor.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.producer.supervisor"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/supervisor.py src/substrate/producer/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/supervisor.py src/substrate/producer/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/test_structure.py` returns 0

## observation contract

None; no run uses the class yet. From card 136 on, `tests/runtime/test_budget_wall_seconds.py`, `test_cancel_producer.py`, `test_cancel_before_start.py`, `test_cancel_others.py`, `test_producer_timeout_error.py` and `test_runtime_liveness.py` run it.

## rules

- 11: whoever runs a Producer knows tasks, timers and caps; the Producer does not.
- 15: what is known of one instance is one object, where it was spread over five collections.
- 19: the order of the handlers goes from the particular error to the rest, and the last line of each records it.
- 20: every task has an owner, which waits for it or cancels it.

## done criteria

`ProducerSupervisor` runs Producers from their bodies and Budgets and names no `Registration`.

## notes

The class has no test of its own here, because the six files named above cover each of its paths through a run. The face of `producer/` does not name it: importing it there would load `bus/` for every module that needs only a Producer, as `FORM-substrate.md` says of `embedded`.

`EventCapExceededError` is raised and caught here and nowhere else. It has no leading underscore because it now crosses a module boundary.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
