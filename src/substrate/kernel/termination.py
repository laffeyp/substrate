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
    CONTINUE = "continue"
    FINALISE_RUN = "finalise-run"
    CANCEL_OTHERS = "cancel-others"
    PAUSE_AWAIT_INPUT = "pause-await-input"


@dataclass(frozen=True)
class TermContext:
    event: Any
    quiescent: bool
    running: int
    started: int
    completed: int
    counts: Callable[[str], int]


class TerminationPolicy:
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
        self.members = members
        self.resumable = resumable

    def leaves(self) -> list["TerminationPolicy"]:
        if not self.members:
            return [self]
        return [leaf for member in self.members for leaf in member.leaves()]

    def decide(self, ctx: TermContext) -> Decision:
        return self._fn(ctx)

    def finalisation_payload(self, ctx: TermContext) -> Any | None:
        return self.finalisation(ctx) if self.finalisation is not None else None


def quiescence() -> TerminationPolicy:
    return TerminationPolicy(
        "quiescence",
        lambda c: Decision.FINALISE_RUN if (c.quiescent and c.running == 0) else Decision.CONTINUE,
    )
