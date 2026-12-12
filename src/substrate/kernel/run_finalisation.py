# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a run's terminal frames carry: the payloads the Runtime writes when the TerminationPolicy
ends or pauses the run, and when the writer fails."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from .encoding import SafeCanonical, try_canonical
from .errors import describe_error
from .kinds import RunFailureReason
from .termination import Decision, TermContext, TerminationPolicy


@dataclass(frozen=True)
class Finalisation:
    frame_payload: dict[str, Any]
    result_payload: Any | None


@dataclass(frozen=True)
class FailureTerminal:
    error: str
    payload: dict[str, Any]


def matched_payload(termination: TerminationPolicy, decision: Decision) -> dict[str, Any]:
    if decision is Decision.PAUSE_AWAIT_INPUT:
        return {
            "policy": termination.name,
            "decision": decision.value,
            "resume_condition": termination.resume_condition,
        }
    return {"policy": termination.name, "decision": decision.value}


def finalisation_payloads(
    termination: TerminationPolicy,
    context: TermContext,
    offload: Callable[[SafeCanonical], tuple[Any, Any]],
) -> Finalisation:
    # The policy may attach a final output payload (RunFinalised.finalisation_payload
    # → RunResult.finalisation_payload). Sanitize it: a non-canonical (or raising)
    # payload does not crash finalisation, but the drop is NOT silent — the reason is
    # recorded on the RunFinalised frame (nothing consequential is silent, product §1).
    payload: dict[str, Any] = {}
    fingerprint: Any = None
    result_payload: Any | None = None
    drop_reason: str | None = None
    try:
        fingerprint = termination.finalisation_payload(context)
    except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
        drop_reason = f"finalisation callback raised: {describe_error(exc)}"
    if fingerprint is not None and drop_reason is None:
        sc = try_canonical(fingerprint)
        if sc.ok:
            # Claim Check split (Sprint 095): the record carries the stub when
            # oversized; RunResult carries the payload. Sprint 092a changed
            # offload_payload to return (disk, memory) and missed this caller,
            # which stored the 2-tuple itself (test_robustness caught it).
            disk_payload, result_payload = offload(sc)
            payload["finalisation_payload"] = disk_payload
        else:
            drop_reason = f"finalisation payload not canonical: {sc.reason} at {sc.at_path}"
    if drop_reason is not None:
        payload["finalisation_payload_dropped"] = drop_reason
    return Finalisation(frame_payload=payload, result_payload=result_payload)


def kernel_error_terminal(exc: Exception) -> FailureTerminal:
    error = describe_error(exc)
    return FailureTerminal(
        error=error,
        payload={"reason": RunFailureReason.KERNEL_ERROR, "error": error},
    )


def stuck_quiescent_terminal(termination: TerminationPolicy) -> FailureTerminal:
    policy = termination.name
    message = (
        f"RunStuckQuiescent: the run went quiescent (no inflight Producers, no queued or "
        f"control work) but TerminationPolicy {policy!r} returned CONTINUE, so it can never "
        f"finalise. A resumable run MUST finalise on a PROCESS-LOCAL condition (quiescence "
        f"or a count threshold), not all_completed — see Runtime.resume / pause_await_input."
    )
    return FailureTerminal(
        error=message,
        payload={
            "reason": RunFailureReason.STUCK_QUIESCENT,
            "policy": policy,
            "error": message,
        },
    )
