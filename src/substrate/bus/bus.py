# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Bus: the single writer that admits events, orders them, and runs the append cycle."""

from __future__ import annotations

import asyncio
import time
from collections import deque
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

import msgspec

from ..encoding import content_hash
from ..event import Event, ProducerRef
from ..event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..event.lifecycle import LifecycleEvent, RunFailureReason, RunFinalised
from ..record.sidecar import DiagnosticSidecar
from ..runtime.payload_resolution import (
    Emission,
    ExternalEmission,
    Lifecycle,
    ResolvedEvent,
    resolve_lifecycle,
    resolve_pending,
)
from ..runtime.run_result import RunPhase
from ..runtime.subscription_index import SubscriptionIndex
from ..runtime.trigger_firing import Firing
from ..trigger.context import TriggerContext
from ..utils import describe_error
from .exceptions import ReentrantAppendError

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..runtime.execution import Runtime
    from ..topology.registration import Registration


_STUCK_QUIESCENT_POLLS = 2


# NOTE: Here the ideas, while functional, still seem to be confused. The bus is part of a topology,
# its the main way information moves. Here the Registration is the interface to the topology, which
# is an example of the indirection we need to eventually refactor. Bus should have a relationship to
# Views, Events, Producers etc, -- things that really touch the actual Bus need to be modeled as
# such. It may be that the conceptual map is not yet fully made explicit, but it should be implicit
# and enumerable from the definitions we already have.
class Bus:
    def __init__(
        self,
        reg: Registration,
        record: RecordWriter,
        runtime: Runtime,
        *,
        budget_us: int,
        hysteresis_k: int,
        admission_bound: int,
        poll_s: float,
        diagnostics: DiagnosticSidecar | None = None,
    ) -> None:
        self._reg = reg
        self._record = record
        self._runtime = runtime
        self.admission_bound = admission_bound
        self.poll_s = poll_s
        self.inbox: asyncio.Queue[Any] = asyncio.Queue()
        self.credits = asyncio.Semaphore(admission_bound)
        self.control: deque[Any] = deque()
        self.scheduled: list[tuple[str, Any, str, str | None]] = []
        self.next_seq = 0
        self.in_cycle = False
        self.staged: dict[str, Any] = {}
        self.counts: dict[str, int] = {}
        self.inflight = 0
        self.started_total = 0
        self.ended_total = 0
        self._view_items = list(reg.views.items())
        self._view_index = SubscriptionIndex([v.subscription for _, v in self._view_items])
        self._route_index = SubscriptionIndex([r.subscription for r in reg.routes])
        self._firing = Firing(
            reg.triggers,
            SubscriptionIndex([t.subscription for t in reg.triggers]),
            record,
            budget_us=budget_us,
            hysteresis_k=hysteresis_k,
            diagnostics=diagnostics,
            append_control=self.enqueue_control_event,
            schedule=self.scheduled.append,
        )

    async def submit_emission(
        self, producer: ProducerRef | dict[str, Any], emitted: object
    ) -> None:
        if self.in_cycle:
            raise ReentrantAppendError(
                "submit() reached synchronously from inside the append cycle"
            )
        await self.credits.acquire()
        if isinstance(producer, dict):
            producer = ProducerRef(**producer)
        self.inbox.put_nowait(Emission(producer, emitted))

    async def run_writer_loop(self) -> None:
        rt = self._runtime
        stuck_quiescent = 0
        while rt._phase is RunPhase.RUNNING:
            try:
                msg = await asyncio.wait_for(self.inbox.get(), timeout=self.poll_s)
            except asyncio.TimeoutError:
                if self.inflight == 0 and self.inbox.empty() and not self.control:
                    rt.terminator.consult(None, quiescent=True)
                    if rt._phase is RunPhase.RUNNING:
                        stuck_quiescent += 1
                        if stuck_quiescent >= _STUCK_QUIESCENT_POLLS:
                            rt.terminator.fail_stuck_quiescent()
                            break
                continue
            stuck_quiescent = 0
            batch = [msg]
            while True:
                try:
                    batch.append(self.inbox.get_nowait())
                except asyncio.QueueEmpty:
                    break
            for i, item in enumerate(batch):
                if rt._phase is not RunPhase.RUNNING:
                    for rest in batch[i:]:
                        if isinstance(rest, Emission):
                            self.credits.release()
                    break
                if isinstance(item, Emission):
                    self.credits.release()
                self.process_event(item)
                rt._flush_scheduled()
                if rt._last_event is not None:
                    rt.terminator.consult(rt._last_event, quiescent=False)
            if rt._stats is not None:
                rt._stats.sample(
                    {
                        "at_seq": self.next_seq - 1,
                        "admission_depth": self.inbox.qsize(),
                        "control_queue_depth": len(self.control),
                        "started_total": self.started_total,
                        "ended_total": self.ended_total,
                        "quarantined_count": self._firing.quarantined_count,
                    }
                )

    def process_event(
        self, pending: Emission | ExternalEmission | LifecycleEvent | Lifecycle
    ) -> None:
        if self._runtime._phase.is_terminal:
            return
        self.in_cycle = True
        try:
            event = self.append_event(resolve_pending(self._reg, self._record, pending))
            self._track_lifecycle(event)
            for ordinal in self._view_index.select(event):
                vname, view = self._view_items[ordinal]
                try:
                    view.update(event)
                except Exception as exc:  # noqa: BLE001 — §6.3: a View raising in update() is fatal
                    self._view_failure(vname, event.seq, exc)
                    return
            self.stage_routes(event)
            self.evaluate_triggers(event)
        finally:
            self.in_cycle = False
        while self.control:
            self.process_event(self.control.popleft())

    def enqueue_control_event(self, kind: str, payload: dict[str, Any]) -> None:
        self.control.append(Lifecycle(kind, payload))

    def evaluate_triggers(self, event: Event) -> None:
        context = TriggerContext(
            event=event,
            views=MappingProxyType(self._reg.views),
            staged=MappingProxyType(self.staged),
        )
        self._firing.evaluate(event, context)

    def append_envelope(
        self,
        kind: str,
        schema: str,
        producer: ProducerRef | None,
        payload: dict[str, Any],
    ) -> Event:
        return self.write_event(ResolvedEvent(kind, schema, producer, payload, payload))

    def write_event(self, resolved: ResolvedEvent) -> Event:
        event = resolved.recorded_event(self.next_seq, time.time())
        self._record.append(event)
        self.next_seq = event.seq + 1
        return event

    def append_event(self, resolved: ResolvedEvent) -> Event:
        event = msgspec.structs.replace(self.write_event(resolved), payload=resolved.live_payload)
        self.counts[event.kind] = self.counts.get(event.kind, 0) + 1
        self._runtime._last_event = event
        self._runtime._final_event = event
        return event

    def _track_lifecycle(self, event: Event) -> None:
        if event.kind == PRODUCER_STARTED:
            self.started_total += 1
        elif event.kind in (
            PRODUCER_COMPLETED,
            PRODUCER_FAILED,
            PRODUCER_CANCELLED,
        ):
            self.ended_total += 1
            self.inflight = max(0, self.inflight - 1)

    def _view_failure(self, view_name: str, seq: int, exc: Exception) -> None:
        finalised = RunFinalised(
            reason=RunFailureReason.VIEW_FAILURE,
            view=view_name,
            seq=seq,
            error=describe_error(exc),
        )
        self.append_event(resolve_lifecycle(finalised))
        self.control.clear()
        self._runtime._phase = RunPhase.FAILED

    def stage_routes(self, event: Event) -> None:
        routes = self._reg.routes
        for ordinal in self._route_index.select(event):
            r = routes[ordinal]
            try:
                message = r.transform(event)
            except Exception as exc:  # noqa: BLE001 — design §6.3: route transform raises -> InputBuildFailed
                self.control.append(
                    Lifecycle(
                        INPUT_BUILD_FAILED,
                        {"route_id": r.id, "firing_key": None, "error": describe_error(exc)},
                    )
                )
                continue
            self.staged[r.slot] = message
            self.control.append(
                Lifecycle(
                    INJECTION_APPLIED,
                    {
                        "route_id": r.id,
                        "target_input_slot": r.slot,
                        "message_sha256": content_hash(message),
                    },
                )
            )
