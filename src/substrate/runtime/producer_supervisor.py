# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The ProducerSupervisor: the Producer tasks, their budgets, and cancellation.

Extracted from the Runtime (refactor stage 4). The supervisor owns the live
Producer tasks (`tasks`, `task_by_instance`), the maps that name each instance's kind and
parent (`kind_by_instance`, `parent_by_instance`), the cancel-reason annotations
(`cancel_reasons`), the per-instance began set, and the per-producer wall-clock and
event-count budget enforcement. It exposes `live_instances()` — the instance -> kind map
the session registry and the interrupt tests read to find a live model or tool — so no
caller outside the kernel reaches into the run's private state for it.

This is a behaviour-preserving extraction (Extract Class + Hide Delegate): every recorded
frame is byte-identical to the Runtime-owned version — the ProducerStarted/Completed
frames, the ProducerFailed budget block, and the ProducerCancelled cause are unchanged, and
budget enforcement and cancellation ordering are unchanged. Only the HOME of the supervision
state and jobs changed. The Runtime constructs one supervisor per run, wires it to the Bus,
and delegates to it; the Bus submits a Producer's emissions through `_submit_emission` and
starts scheduled Producers through the supervisor's `flush_scheduled`.
"""

from __future__ import annotations

import asyncio
from typing import Any

from .._support.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    TERMINATION_MATCHED,
)
from .._support.errors import describe_error
from ..event import Event
from ..bus import Bus
from .payload_resolution import Lifecycle
from ..termination.policy import Decision
from ..topology.registration import Registration

BUDGET_EXCEEDED_AXIS_WALL_SECONDS = "wall_seconds"
BUDGET_EXCEEDED_AXIS_EVENT_COUNTS = "event_counts"
BUDGET_EXCEEDED_ERROR_TAG = "budget_exceeded"


class _EventCapExceeded(Exception):
    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason


class ProducerSupervisor:
    def __init__(self, reg: Registration, bus: Bus) -> None:
        self._reg = reg
        self._bus = bus
        self.tasks: set[asyncio.Task[None]] = set()
        self.task_by_instance: dict[str, asyncio.Task[None]] = {}
        self.kind_by_instance: dict[str, str] = {}
        self.parent_by_instance: dict[str, str | None] = {}
        self.cancel_reasons: dict[str, dict[str, Any]] = {}
        self.began: set[str] = set()

    def live_instances(self) -> dict[str, str]:
        return self.kind_by_instance

    def flush_scheduled(self) -> None:
        bus = self._bus
        while bus.scheduled:
            kind, inp, instance, parent = bus.scheduled.pop(0)
            bus.inflight += 1
            task = asyncio.create_task(self._producer_task(kind, inp, instance, parent))
            self.tasks.add(task)
            self.task_by_instance[instance] = task
            self.kind_by_instance[instance] = kind
            self.parent_by_instance[instance] = parent

            def _done(
                t: asyncio.Task[None],
                inst: str = instance,
                ref: dict[str, Any] = {"kind": kind, "instance": instance, "parent": parent},  # noqa: B006 — one dict per task, bound at its creation
            ) -> None:
                if t.cancelled() and inst not in self.began:
                    cancel: dict[str, Any] = {"producer": ref}
                    reason = self.cancel_reasons.get(inst) or {}
                    if "cause" in reason:
                        cancel["cause"] = reason["cause"]
                    if reason.get("caller") is not None:
                        cancel["caller"] = reason["caller"]
                    self._bus.inbox.put_nowait(Lifecycle(PRODUCER_STARTED, {"producer": ref}))
                    self._bus.inbox.put_nowait(Lifecycle(PRODUCER_CANCELLED, cancel))
                self.began.discard(inst)
                self.tasks.discard(t)
                self.task_by_instance.pop(inst, None)
                self.kind_by_instance.pop(inst, None)
                self.parent_by_instance.pop(inst, None)
                self.cancel_reasons.pop(inst, None)

            task.add_done_callback(_done)

    async def _producer_task(self, kind: str, inp: Any, instance: str, parent: str | None) -> None:
        ref = {"kind": kind, "instance": instance, "parent": parent}
        inbox = self._bus.inbox
        self.began.add(instance)
        inbox.put_nowait(Lifecycle(PRODUCER_STARTED, {"producer": ref}))
        producer_kind = self._reg.producer_kinds[kind]
        budget = producer_kind.budget
        wall_cap = budget.wall_seconds if budget is not None else None
        count_caps = budget.event_counts if budget is not None and budget.event_counts else {}
        emitted: dict[str, int] = {}
        wall_timer = asyncio.timeout(float(wall_cap.limit)) if wall_cap is not None else None
        try:
            start = producer_kind.factory()

            async def _consume() -> None:
                async for obj in start(inp):
                    cap = count_caps.get(type(obj).__name__)
                    if cap is not None:
                        n = emitted.get(type(obj).__name__, 0) + 1
                        if n > cap.limit:
                            raise _EventCapExceeded(type(obj).__name__, cap.limit, cap.reason)
                        emitted[type(obj).__name__] = n
                    await self._bus.submit_emission(ref, obj)

            if wall_timer is not None:
                async with wall_timer:
                    await _consume()
            else:
                await _consume()
            inbox.put_nowait(Lifecycle(PRODUCER_COMPLETED, {"producer": ref}))
        except asyncio.CancelledError:
            cancel_payload: dict[str, Any] = {"producer": ref}
            reason = self.cancel_reasons.get(instance)
            if reason is not None:
                if "cause" in reason:
                    cancel_payload["cause"] = reason["cause"]
                if reason.get("caller") is not None:
                    cancel_payload["caller"] = reason["caller"]
            inbox.put_nowait(Lifecycle(PRODUCER_CANCELLED, cancel_payload))
            raise
        except TimeoutError as exc:
            if wall_cap is None or wall_timer is None or not wall_timer.expired():
                inbox.put_nowait(
                    Lifecycle(PRODUCER_FAILED, {"producer": ref, "error": describe_error(exc)})
                )
                return
            payload: dict[str, Any] = {
                "producer": ref,
                "error": BUDGET_EXCEEDED_ERROR_TAG,
                "budget_exceeded": {
                    "axis": BUDGET_EXCEEDED_AXIS_WALL_SECONDS,
                    "limit": float(wall_cap.limit),
                    "reason": wall_cap.reason,
                },
            }
            inbox.put_nowait(Lifecycle(PRODUCER_FAILED, payload))
        except _EventCapExceeded as cap_exc:
            payload = {
                "producer": ref,
                "error": BUDGET_EXCEEDED_ERROR_TAG,
                "budget_exceeded": {
                    "axis": BUDGET_EXCEEDED_AXIS_EVENT_COUNTS,
                    "kind": cap_exc.event_kind,
                    "limit": cap_exc.limit,
                    "reason": cap_exc.reason,
                },
            }
            inbox.put_nowait(Lifecycle(PRODUCER_FAILED, payload))
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            payload = {"producer": ref, "error": describe_error(exc)}
            inner = getattr(exc, "inner_run_id", None)
            if isinstance(inner, str) and inner:
                payload["inner_run_id"] = inner
            inbox.put_nowait(Lifecycle(PRODUCER_FAILED, payload))

    def cancel_others(self, event: Event | None, policy_name: str) -> None:
        subject: str | None = None
        if event is not None:
            if event.producer is not None:
                subject = event.producer.instance
            elif isinstance(event.payload, dict):
                ref = event.payload.get("producer")
                if isinstance(ref, dict):
                    subject = ref.get("instance")
        victims = [
            (inst, task)
            for inst, task in list(self.task_by_instance.items())
            if inst != subject and not task.done()
        ]
        if not victims:
            return
        self._bus.process_event(
            Lifecycle(
                TERMINATION_MATCHED,
                {"policy": policy_name, "decision": Decision.CANCEL_OTHERS.value},
            )
        )
        for inst, task in victims:
            self.cancel_reasons[inst] = {"cause": "policy", "caller": policy_name}
            task.cancel()

    def cancel_producer(
        self,
        instance: str,
        *,
        cause: str = "external",
        caller: str | None = None,
    ) -> dict[str, Any] | None:
        task = self.task_by_instance.get(instance)
        kind = self.kind_by_instance.get(instance)
        if task is None or kind is None or task.done():
            return None
        reason: dict[str, Any] = {"cause": cause}
        if caller is not None:
            reason["caller"] = caller
        self.cancel_reasons[instance] = reason
        parent = self.parent_by_instance.get(instance)
        task.cancel()
        return {"kind": kind, "instance": instance, "parent": parent}
