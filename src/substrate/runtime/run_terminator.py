# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a run ends: the TerminationPolicy is consulted and the terminal frames are written."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol

from ..event import Event
from ..termination.policy import Decision, TermContext, TerminationPolicy
from .payload_resolution import offload_payload, resolve_lifecycle
from .run_finalisation import (
    build_finalisation,
    build_kernel_error_finalised,
    build_stuck_quiescent_finalised,
    build_termination_matched,
)
from .run_result import RunPhase

if TYPE_CHECKING:
    from ..bus import Bus
    from ..record.record_writer import RecordWriter
    from .producer_supervisor import ProducerSupervisor


class _RunState(Protocol):
    _phase: RunPhase

    @property
    def _bus(self) -> Bus: ...

    @property
    def _record(self) -> RecordWriter: ...

    @property
    def _supervisor(self) -> ProducerSupervisor: ...

    @property
    def _established(self) -> bool: ...

    @property
    def _record_closed(self) -> bool: ...


class RunTerminator:
    def __init__(self, runtime: _RunState, termination: TerminationPolicy) -> None:
        self._runtime = runtime
        self._termination = termination
        self.final_payload: Any | None = None

    def consult(self, event: Event | None, *, quiescent: bool) -> None:
        rt = self._runtime
        if rt._phase is not RunPhase.RUNNING:
            return
        bus = rt._bus
        context = TermContext(
            event=event,
            quiescent=quiescent,
            running=bus.inflight,
            started=bus.started_total,
            completed=bus.ended_total,
            counts=lambda k: bus.counts.get(k, 0),
        )
        decision = self._termination.decide(context)
        if decision is Decision.FINALISE_RUN:
            bus.process_event(build_termination_matched(self._termination, decision))
            finalisation = build_finalisation(
                self._termination, context, lambda sc: offload_payload(rt._record, sc)
            )
            self.final_payload = finalisation.result_payload
            bus.process_event(finalisation.event)
            if rt._phase is RunPhase.RUNNING:
                rt._phase = RunPhase.FINALISED
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            bus.process_event(build_termination_matched(self._termination, decision))
            rt._phase = RunPhase.PAUSED
        elif decision is Decision.CANCEL_OTHERS:
            rt._supervisor.cancel_others(event, self._termination.name)

    def fail_stuck_quiescent(self) -> None:
        rt = self._runtime
        finalised = build_stuck_quiescent_finalised(self._termination)
        if not rt._record_closed:
            try:
                rt._bus.write_event(resolve_lifecycle(finalised))
            except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
                pass
        rt._phase = RunPhase.FAILED

    def record_kernel_error(self, exc: Exception) -> None:
        rt = self._runtime
        bus = getattr(rt, "_bus", None)
        if not rt._established or bus is None or rt._record_closed:
            return
        try:
            bus.write_event(resolve_lifecycle(build_kernel_error_finalised(exc)))
        except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
            pass
