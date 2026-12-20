# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""ProducerSupervisor, which owns the tasks of a run's Producers, their Budgets and their ends."""

from __future__ import annotations

import asyncio
from collections import Counter
from collections.abc import AsyncGenerator, AsyncIterable, Iterable, Mapping
from contextlib import AbstractAsyncContextManager, aclosing, nullcontext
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
                async with _closing(emissions):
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
            cap = caps.get(kind)
            if cap is not None:
                emitted[kind] += 1
                if emitted[kind] > cap.limit:
                    raise EventCapExceededError(kind, cap.limit, cap.reason)
            await self._bus.submit(producer, emission)


def _closing(emissions: AsyncIterable[object]) -> AbstractAsyncContextManager[object]:
    return aclosing(emissions) if isinstance(emissions, AsyncGenerator) else nullcontext()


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
