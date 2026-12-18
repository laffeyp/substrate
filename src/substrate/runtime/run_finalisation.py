# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the lifecycle events a run records when it ends, pauses or fails."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from ..encoding import SafeCanonical, try_canonical
from ..event.lifecycle import RunFailureReason, RunFinalised, TerminationMatched
from ..termination.policy import Decision, TermContext, TerminationPolicy
from ..utils import describe_error


@dataclass(frozen=True)
class Finalisation:
    event: RunFinalised
    result_payload: Any | None


def build_termination_matched(
    termination: TerminationPolicy, decision: Decision
) -> TerminationMatched:
    if decision is Decision.PAUSE_AWAIT_INPUT:
        return TerminationMatched(
            policy=termination.name,
            decision=decision.value,
            resume_condition=termination.resume_condition,
        )
    return TerminationMatched(policy=termination.name, decision=decision.value)


def build_finalisation(
    termination: TerminationPolicy,
    context: TermContext,
    offload: Callable[[SafeCanonical], tuple[Any, Any]],
) -> Finalisation:
    try:
        payload = termination.finalisation_payload(context)
    except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
        return _without_payload(f"finalisation callback raised: {describe_error(exc)}")
    if payload is None:
        return Finalisation(event=RunFinalised(), result_payload=None)
    canonical = try_canonical(payload)
    if not canonical.ok:
        return _without_payload(
            f"finalisation payload not canonical: {canonical.reason} at {canonical.at_path}"
        )
    recorded, live = offload(canonical)
    return Finalisation(event=RunFinalised(finalisation_payload=recorded), result_payload=live)


def _without_payload(reason: str) -> Finalisation:
    finalised = RunFinalised(finalisation_payload_dropped=reason)
    return Finalisation(event=finalised, result_payload=None)


def build_kernel_error_finalised(exc: Exception) -> RunFinalised:
    return RunFinalised(reason=RunFailureReason.KERNEL_ERROR, error=describe_error(exc))


def build_stuck_quiescent_finalised(termination: TerminationPolicy) -> RunFinalised:
    policy = termination.name
    message = (
        f"RunStuckQuiescent: the run went quiescent (no inflight Producers, no queued or "
        f"control work) but TerminationPolicy {policy!r} returned CONTINUE, so it can never "
        f"finalise. A resumable run MUST finalise on a PROCESS-LOCAL condition (quiescence "
        f"or a count threshold), not all_completed — see Runtime.resume / pause_await_input."
    )
    return RunFinalised(reason=RunFailureReason.STUCK_QUIESCENT, policy=policy, error=message)
