# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The ProducerSupervisor: the Producer tasks of a run, their budgets, and their cancellation."""

from __future__ import annotations

import asyncio
from collections import Counter
from collections.abc import AsyncIterable, Mapping
from functools import partial
from typing import Any

from msgspec import UNSET
from msgspec.structs import asdict

from ..bus import Bus
from ..event import Event, ProducerRef
from ..event.lifecycle import (
    ProducerCancelled,
    ProducerCompleted,
    ProducerFailed,
    ProducerStarted,
    TerminationMatched,
)
from ..termination.policy import Decision
from ..topology.registration import Budget, Cap, Registration
from ..utils import describe_error
from .exceptions import _EventCapExceededError

BUDGET_EXCEEDED_AXIS_WALL_SECONDS = "wall_seconds"
BUDGET_EXCEEDED_AXIS_EVENT_COUNTS = "event_counts"
BUDGET_EXCEEDED_ERROR_TAG = "budget_exceeded"


class ProducerSupervisor:
    def __init__(self, reg: Registration, bus: Bus) -> None:
        self._reg = reg
        self._bus = bus
        self.tasks: set[asyncio.Task[None]] = set()
        self.task_by_instance: dict[str, asyncio.Task[None]] = {}
        self.producer_by_instance: dict[str, ProducerRef] = {}
        self.cancel_reasons: dict[str, ProducerCancelled] = {}
        self.began: set[str] = set()

    def live_instances(self) -> dict[str, str]:
        live = list(self.producer_by_instance.items())
        return {instance: producer.kind for instance, producer in live}

    def flush_scheduled(self) -> None:
        bus = self._bus
        while bus.scheduled:
            kind, producer_input, instance, parent = bus.scheduled.pop(0)
            bus.inflight += 1
            producer = ProducerRef(kind=kind, instance=instance, parent=parent)
            task = asyncio.create_task(self._run_producer(producer, producer_input))
            self.tasks.add(task)
            self.task_by_instance[instance] = task
            self.producer_by_instance[instance] = producer
            task.add_done_callback(partial(self._settle, producer))

    def _settle(self, producer: ProducerRef, task: asyncio.Task[None]) -> None:
        if task.cancelled() and producer.instance not in self.began:
            self._record_never_began(producer)
        self._forget(producer, task)

    def _record_never_began(self, producer: ProducerRef) -> None:
        self._bus.inbox.put_nowait(ProducerStarted(producer=producer))
        self._bus.inbox.put_nowait(self._cancellation(producer))

    def _forget(self, producer: ProducerRef, task: asyncio.Task[None]) -> None:
        self.began.discard(producer.instance)
        self.tasks.discard(task)
        self.task_by_instance.pop(producer.instance, None)
        self.producer_by_instance.pop(producer.instance, None)
        self.cancel_reasons.pop(producer.instance, None)

    def _cancellation(self, producer: ProducerRef) -> ProducerCancelled:
        return self.cancel_reasons.get(producer.instance, ProducerCancelled(producer=producer))

    async def _run_producer(self, producer: ProducerRef, producer_input: object) -> None:
        inbox = self._bus.inbox
        self.began.add(producer.instance)
        inbox.put_nowait(ProducerStarted(producer=producer))
        producer_kind = self._reg.producer_kinds[producer.kind]
        budget = producer_kind.budget or Budget()
        wall_cap = budget.wall_seconds
        wall_timer = asyncio.timeout(float(wall_cap.limit) if wall_cap is not None else None)
        try:
            start = producer_kind.factory()
            async with wall_timer:
                emissions = start(producer_input)
                await self._submit_emissions(producer, emissions, budget.event_counts or {})
            inbox.put_nowait(ProducerCompleted(producer=producer))
        except asyncio.CancelledError:
            inbox.put_nowait(self._cancellation(producer))
            raise
        except TimeoutError as exc:
            if wall_cap is None or not wall_timer.expired():
                inbox.put_nowait(ProducerFailed(producer=producer, error=describe_error(exc)))
            else:
                inbox.put_nowait(_over_wall_cap(producer, wall_cap))
        except _EventCapExceededError as exc:
            inbox.put_nowait(_over_event_cap(producer, exc))
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            inbox.put_nowait(_failure(producer, exc))

    async def _submit_emissions(
        self, producer: ProducerRef, emissions: AsyncIterable[object], caps: Mapping[str, Cap]
    ) -> None:
        emitted: Counter[str] = Counter()
        async for emission in emissions:
            kind = type(emission).__name__
            cap = caps.get(kind)
            if cap is not None:
                emitted[kind] += 1
                if emitted[kind] > cap.limit:
                    raise _EventCapExceededError(kind, cap.limit, cap.reason)
            await self._bus.submit_emission(producer, emission)

    def cancel_others(self, event: Event | None, policy_name: str) -> None:
        subject = _subject_of(event) if event is not None else None
        victims = [
            (inst, task)
            for inst, task in list(self.task_by_instance.items())
            if inst != subject and not task.done()
        ]
        if not victims:
            return
        self._bus.process_event(
            TerminationMatched(policy=policy_name, decision=Decision.CANCEL_OTHERS.value)
        )
        for inst, task in victims:
            self.cancel_reasons[inst] = ProducerCancelled(
                producer=self.producer_by_instance[inst],
                cause="policy",
                caller=policy_name,
            )
            task.cancel()

    def cancel_producer(
        self,
        instance: str,
        *,
        cause: str = "external",
        caller: str | None = None,
    ) -> dict[str, Any] | None:
        task = self.task_by_instance.get(instance)
        producer = self.producer_by_instance.get(instance)
        if task is None or producer is None or task.done():
            return None
        self.cancel_reasons[instance] = ProducerCancelled(
            producer=producer,
            cause=cause,
            caller=caller if caller is not None else UNSET,
        )
        task.cancel()
        return asdict(producer)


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


def _over_event_cap(producer: ProducerRef, exceeded: _EventCapExceededError) -> ProducerFailed:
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
