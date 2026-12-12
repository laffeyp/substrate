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

from .envelope import Event
from .kinds import (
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
from .termination import Decision, TermContext, TerminationPolicy

if TYPE_CHECKING:
    from .runtime import Runtime


class RunTerminator:
    """Decides how one run ends and appends its terminal frames. One instance per run."""

    def __init__(self, runtime: Runtime, termination: TerminationPolicy) -> None:
        # Back-reference to the Runtime for the Bus, the supervisor and the record (built after
        # this object, so read when a method runs) and for the phase and kernel-error fields.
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
            bus.cycle(Lifecycle(TERMINATION_MATCHED, matched_payload(self._termination, decision)))
            finalisation = finalisation_payloads(
                self._termination, context, lambda sc: offload_payload(rt._record, sc)
            )
            self.final_payload = finalisation.result_payload
            bus.cycle(Lifecycle(RUN_FINALISED, finalisation.frame_payload))
            # A view-failure mid-cascade may already have set FAILED; do not override it.
            if rt._phase is RunPhase.RUNNING:
                rt._phase = RunPhase.FINALISED
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            bus.cycle(Lifecycle(TERMINATION_MATCHED, matched_payload(self._termination, decision)))
            rt._phase = RunPhase.PAUSED
        elif decision is Decision.CANCEL_OTHERS:
            rt._supervisor.cancel_others(event, self._termination.name)

    def fail_stuck_quiescent(self) -> None:
        """The run is fully quiescent yet the TerminationPolicy will not finalise — it can never
        finalise (no inflight work and, with logical cooldowns, no event can ever arrive), so it
        would otherwise hang forever. Turn that silent hang into a LOUD signal: record a
        RunFinalised with reason "stuck_quiescent" naming the policy (citable on the log) and
        fail the run. The canonical cause is a RESUMABLE run whose terminal is all_completed —
        the pause leaves a Producer's start without a durable end, so restored started>ended and
        completed>=started is unmeetable; the fix is a process-local terminal (quiescence /
        threshold). (Nothing consequential is silent — product §1.)"""
        rt = self._runtime
        terminal = stuck_quiescent_terminal(self._termination)
        rt._kernel_error = terminal.error
        if not rt._record_closed:
            try:
                rt._bus._append(  # the one append path assigns the seq and advances next_seq
                    RUN_FINALISED,
                    f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}",
                    None,
                    terminal.payload,
                )
            except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
                pass  # best-effort; the finally still closes the record
        rt._phase = RunPhase.FAILED

    def record_kernel_error(self, exc: Exception) -> None:
        """On a writer-internal raise (§6.3 "the writer itself raises"), record the failure
        on the log through the one append path if the cycle, record and state exist and the
        record is still open — so a kernel bug is not silent. Best-effort: a further failure
        here is swallowed (the run is already failing; the finally will still close the record).
        Guards on the Bus as well as the run being established: the append path is a Bus
        method, so a failure before the Bus is constructed (no user code or I/O runs in that
        window) has no seq to assign and records nothing — the finally still closes the
        record."""
        rt = self._runtime
        bus = getattr(rt, "_bus", None)
        if not rt._established or bus is None or rt._record_closed:
            return
        try:
            bus._append(  # the one append path assigns the seq and advances next_seq
                RUN_FINALISED,
                f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}",
                None,
                kernel_error_terminal(exc).payload,
            )
        except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
            pass  # already failing; do not mask the original error or block the finally
