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

_ENDED_KINDS = frozenset({PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_CANCELLED})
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
        self._ended = 0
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
        return self._ended

    @property
    def has_starts(self) -> bool:
        return bool(self._starts)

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
        for _ in range(self._inbox.qsize()):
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
        self._ended = sum(counts[kind] for kind in _ENDED_KINDS)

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
            self._ended += 1
            self._running = max(0, self._running - 1)
        self._deliver(event)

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

    def _deliver(self, event: Event) -> None:
        for view in self._view_dispatch.parts_reached_by(event):
            try:
                view.update(event)
            except Exception as exc:  # noqa: BLE001 — a View that raises ends the run, and the last event says which
                self._end_on_view_failure(view, event.seq, exc)
                return
        self._stage_routes(event)
        self._answer_triggers(event)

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
