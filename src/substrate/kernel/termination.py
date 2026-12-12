# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""TerminationPolicy + the standard recipe set (kernel §8; F-TERM-1, F-LIFE-2).

A TerminationPolicy interprets the run state (the just-processed event, the
completion/failure counts, quiescence) into a Decision. The contract is the callback;
the recipes ship on top as named convenience functions (kernel §8). Per-Producer and
per-run scoping compose per the kernel; v0.1 ships the run-scoped recipes the
reference topologies need.
"""

from __future__ import annotations

import enum
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


class Decision(enum.StrEnum):
    """The verdict a TerminationPolicy returns each cycle. v1.0 ships four of the kernel §8
    outcomes: CONTINUE (do nothing), FINALISE_RUN (end the run), CANCEL_OTHERS (cancel every
    other live Producer), PAUSE_AWAIT_INPUT (halt, resumable). Recorded on
    substrate.TerminationMatched. (The fifth kernel outcome, `let-finish` — drain in-flight then
    finalise — is DEFERRED post-1.0: it has no runtime dispatch branch yet, so shipping the enum
    value would be a silent no-op. See CONTRIBUTING.md's deferral list.)"""

    CONTINUE = "continue"
    FINALISE_RUN = "finalise-run"
    CANCEL_OTHERS = "cancel-others"
    PAUSE_AWAIT_INPUT = "pause-await-input"


@dataclass(frozen=True)
class TermContext:
    """What a TerminationPolicy sees. `event` is the just-appended event (or None on a
    pure quiescence check). `counts(kind)` returns the run's count of that event kind."""

    event: Any
    quiescent: bool
    running: int
    started: int
    completed: int
    counts: Callable[[str], int]


class TerminationPolicy:
    """A named decision callback. `name` is recorded in substrate.TerminationMatched.

    `finalisation`, when set, is a callable run at finalise-run time that produces the
    run's final output payload; it is recorded in substrate.RunFinalised.finalisation_payload
    and surfaced on RunResult.finalisation_payload. None → no payload (an empty RunFinalised).
    The payload must be canonical (§4.2); a non-canonical payload is dropped to None with the
    failure noted, never crashing finalisation."""

    def __init__(
        self,
        name: str,
        fn: Callable[[TermContext], Decision],
        resume_condition: str | None = None,
        finalisation: Callable[[TermContext], Any] | None = None,
        *,
        members: tuple["TerminationPolicy", ...] = (),
        resumable: bool = True,
    ) -> None:
        self.name = name
        self._fn = fn
        self.resume_condition = resume_condition
        self.finalisation = finalisation
        # A composed policy's parts (`any_of`, `all_of`), so a check can walk the structure
        # instead of parsing `name` (lens F097).
        self.members = members
        # False when the policy cannot decide correctly across a pause and resume (`all_completed`).
        self.resumable = resumable

    def leaves(self) -> list["TerminationPolicy"]:
        """Every non-composed policy inside this one, at any depth."""
        if not self.members:
            return [self]
        return [leaf for member in self.members for leaf in member.leaves()]

    def decide(self, ctx: TermContext) -> Decision:
        return self._fn(ctx)

    def finalisation_payload(self, ctx: TermContext) -> Any | None:
        """The run's final output payload at finalise time, or None if the policy declares
        none. Exceptions propagate to the caller (which records the failure, not silently)."""
        return self.finalisation(ctx) if self.finalisation is not None else None


def quiescence() -> TerminationPolicy:
    """Finalise when the run goes quiescent: no Producer running, nothing queued.

    This was `quiescence_with_watchdog(seconds)`. No watchdog ever existed: `seconds` only
    capped the writer's 10 ms idle poll, so every value of 0.01 or more did nothing, and call
    sites passing 2400 s or `watchdog_seconds + grade_timeout_seconds` expected a deadline
    the kernel never set. A deadline on one Producer is
    `Budget(wall_seconds=Cap(...))`."""
    return TerminationPolicy(
        "quiescence",
        lambda c: Decision.FINALISE_RUN if (c.quiescent and c.running == 0) else Decision.CONTINUE,
    )
