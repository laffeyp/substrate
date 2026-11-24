# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`RunPhase` — the run's lifecycle enum, the one home both the Runtime and the Bus import.

`RunPhase` replaces the four ad-hoc booleans (terminated/paused/failed/record_closed) with
one explicit lifecycle enum. The Runtime decides the phase (it owns `phase` and the other
per-run outcome fields); the Bus reads it each cycle to stop appending once the run is
terminal. The per-run mutable state that once lived here as one per-run state bag dissolved onto
its two deciders (card 372): the admission/sequencing/cycle/firing state onto
`substrate.kernel.bus.Bus`, the outcome and identity fields onto `substrate.kernel.runtime.Runtime`.
The enum stays in this neutral module so both can import it without an import cycle (the
Runtime imports the Bus, so the Bus cannot import the enum from the Runtime).
"""

from __future__ import annotations

import enum

from ..constants import RunStatus


class RunPhase(enum.StrEnum):
    """The run's lifecycle phase. Legal transitions: RUNNING -> {FINALISED, PAUSED,
    FAILED}; PAUSED is a non-terminal rest (a resume re-enters RUNNING, handled by the
    caller). Terminal phases (FINALISED, FAILED) forbid any further bus append (the
    RUN-BOUNDARY at-most-once rule). `record_closed` is tracked separately (on the Runtime)
    because it is an I/O fact (the fd state), orthogonal to the logical phase."""

    RUNNING = "running"
    # The outcome phases carry RunStatus's strings, the one copy (lens audit F022).
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        """A terminal phase forbids further bus appends (RunFinalised is last-if-present)."""
        return self in (RunPhase.FINALISED, RunPhase.FAILED)
