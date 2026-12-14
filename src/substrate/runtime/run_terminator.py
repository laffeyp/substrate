# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a run ends: consulting the TerminationPolicy, the stuck-quiescent guard, and the
kernel-error terminal frame (technical §6.1, §6.3).

The writer loop (substrate.kernel.bus.Bus) calls `consult` after each event and on each
quiescent idle poll, and `fail_stuck_quiescent` when the policy will never finalise. The
Runtime calls `record_kernel_error` when the writer itself raises. Each is a decision about
how the run ends, and each writes a terminal frame through the Bus. The terminator owns the
run's finalisation payload (`final_payload`, which becomes `RunResult.finalisation_payload`);
the run's phase and kernel-error text stay on the Runtime, which the Bus also reads, so the
terminator writes them through its Runtime reference. The payloads the frames carry are
built in `run_finalisation.py`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..event import Event
from .._support.kinds import (
    LIFECYCLE_SCHEMA_VERSION,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    RunPhase,
)
from .payload_resolution import Lifecycle, offload_payload
from .run_finalisation import (
    finalisation_payloads,
    kernel_error_terminal,
    matched_payload,
    stuck_quiescent_terminal,
)
from ..termination.policy import Decision, TermContext, TerminationPolicy

if TYPE_CHECKING:
    from .execution import Runtime


class RunTerminator:
    def __init__(self, runtime: Runtime, termination: TerminationPolicy) -> None:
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
            bus.process_event(
                Lifecycle(TERMINATION_MATCHED, matched_payload(self._termination, decision))
            )
            finalisation = finalisation_payloads(
                self._termination, context, lambda sc: offload_payload(rt._record, sc)
            )
            self.final_payload = finalisation.result_payload
            bus.process_event(Lifecycle(RUN_FINALISED, finalisation.frame_payload))
            if rt._phase is RunPhase.RUNNING:
                rt._phase = RunPhase.FINALISED
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            bus.process_event(
                Lifecycle(TERMINATION_MATCHED, matched_payload(self._termination, decision))
            )
            rt._phase = RunPhase.PAUSED
        elif decision is Decision.CANCEL_OTHERS:
            rt._supervisor.cancel_others(event, self._termination.name)

    def fail_stuck_quiescent(self) -> None:
        rt = self._runtime
        terminal = stuck_quiescent_terminal(self._termination)
        rt._kernel_error = terminal.error
        if not rt._record_closed:
            try:
                rt._bus.append_envelope(
                    RUN_FINALISED,
                    f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}",
                    None,
                    terminal.payload,
                )
            except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
                pass
        rt._phase = RunPhase.FAILED

    def record_kernel_error(self, exc: Exception) -> None:
        rt = self._runtime
        bus = getattr(rt, "_bus", None)
        if not rt._established or bus is None or rt._record_closed:
            return
        try:
            bus.append_envelope(
                RUN_FINALISED,
                f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}",
                None,
                kernel_error_terminal(exc).payload,
            )
        except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
            pass
