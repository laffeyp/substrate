# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Terminator, which asks a run's TerminationPolicy and carries out what it decides."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from ..bus.phase import RunPhase
from ..encoding import try_canonical
from ..event import Event
from ..event.lifecycle import RunFailureReason, RunFinalised, TerminationMatched
from ..utils import describe_error
from .policy import Decision, TermContext, TerminationPolicy

if TYPE_CHECKING:
    from ..bus.open_bus import OpenBus
    from ..record.record_writer import RecordWriter


class Terminator:
    def __init__(
        self,
        policy: TerminationPolicy,
        bus: OpenBus,
        record: RecordWriter,
        cancel_others: Callable[[Event | None, str], None],
    ) -> None:
        self._policy = policy
        self._bus = bus
        self._record = record
        self._cancel_others = cancel_others
        self._finalisation_payload: Any | None = None

    @property
    def finalisation_payload(self) -> Any | None:  # noqa: ANN401 — a policy may finalise with any value
        return self._finalisation_payload

    def consult(self, event: Event | None) -> None:
        if self._bus.phase is not RunPhase.RUNNING:
            return
        context = TermContext(
            event=event,
            quiescent=event is None,
            running=self._bus.running,
            started=self._bus.started,
            completed=self._bus.ended,
            counts=self._bus.count,
        )
        decision = self._policy.decide(context)
        if decision is Decision.FINALISE_RUN:
            self._finalise(context)
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            self._pause()
        elif decision is Decision.CANCEL_OTHERS:
            self._cancel_others(event, self._policy.name)

    def fail_stuck_quiescent(self) -> None:
        policy = self._policy.name
        message = (
            f"RunStuckQuiescent: the run went quiescent (no inflight Producers, no queued or "
            f"control work) but TerminationPolicy {policy!r} returned CONTINUE, so it can never "
            f"finalise. A resumable run MUST finalise on a PROCESS-LOCAL condition (quiescence "
            f"or a count threshold), not all_completed — see Runtime.resume / pause_await_input."
        )
        self._bus.fail(
            RunFinalised(reason=RunFailureReason.STUCK_QUIESCENT, policy=policy, error=message)
        )

    def _finalise(self, context: TermContext) -> None:
        self._bus.process(
            TerminationMatched(policy=self._policy.name, decision=Decision.FINALISE_RUN.value)
        )
        self._bus.process(self._run_finalised(context))
        self._bus.finish(RunPhase.FINALISED)

    def _pause(self) -> None:
        self._bus.process(
            TerminationMatched(
                policy=self._policy.name,
                decision=Decision.PAUSE_AWAIT_INPUT.value,
                resume_condition=self._policy.resume_condition,
            )
        )
        self._bus.finish(RunPhase.PAUSED)

    def _run_finalised(self, context: TermContext) -> RunFinalised:
        try:
            payload = self._policy.finalisation_payload(context)
        except Exception as exc:  # noqa: BLE001 — a policy's callback that raises is recorded, and the run still ends
            return _without_payload(f"finalisation callback raised: {describe_error(exc)}")
        if payload is None:
            return RunFinalised()
        canonical = try_canonical(payload)
        if not canonical.ok:
            return _without_payload(
                f"finalisation payload not canonical: {canonical.reason} at {canonical.at_path}"
            )
        self._finalisation_payload = canonical.builtins
        stub = self._record.offload(canonical)
        return RunFinalised(finalisation_payload=canonical.builtins if stub is None else stub)


def _without_payload(reason: str) -> RunFinalised:
    return RunFinalised(finalisation_payload_dropped=reason)
