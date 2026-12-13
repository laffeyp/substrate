# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The standard TerminationPolicy recipes (kernel §8; F-TERM-1, F-LIFE-2).

Named convenience constructors built on the kernel primitives `Decision`, `TermContext` and
`TerminationPolicy` (`kernel/policies.py`). v0.1 ships the run-scoped recipes the reference
topologies need.
"""

from __future__ import annotations

from collections.abc import Callable

from .kernel.termination import Decision, TermContext, TerminationPolicy


def threshold_count(kind: str, n: int) -> TerminationPolicy:
    return TerminationPolicy(
        f"threshold_count({kind},{n})",
        lambda c: Decision.FINALISE_RUN if c.counts(kind) >= n else Decision.CONTINUE,
    )


def finalise_on(kind: str) -> TerminationPolicy:
    return TerminationPolicy(
        f"finalise_on({kind})",
        lambda c: (
            Decision.FINALISE_RUN
            if c.event is not None and getattr(c.event, "kind", None) == kind
            else Decision.CONTINUE
        ),
    )


def all_completed() -> TerminationPolicy:
    return TerminationPolicy(
        "all_completed",
        lambda c: (
            Decision.FINALISE_RUN
            if (c.quiescent and c.running == 0 and c.started > 0 and c.completed >= c.started)
            else Decision.CONTINUE
        ),
        resumable=False,
    )


def cancel_all_others(when: Callable[[TermContext], bool]) -> TerminationPolicy:
    return TerminationPolicy(
        "cancel_all_others",
        lambda c: Decision.CANCEL_OTHERS if when(c) else Decision.CONTINUE,
    )


def pause_await_input(
    when: Callable[[TermContext], bool], resume_condition: str
) -> TerminationPolicy:
    return TerminationPolicy(
        "pause_await_input",
        lambda c: Decision.PAUSE_AWAIT_INPUT if when(c) else Decision.CONTINUE,
        resume_condition=resume_condition,
    )


def any_of(*policies: TerminationPolicy) -> TerminationPolicy:
    name = "any_of(" + ",".join(p.name for p in policies) + ")"

    def fn(ctx: TermContext) -> Decision:
        for p in policies:
            d = p.decide(ctx)
            if d is not Decision.CONTINUE:
                return d
        return Decision.CONTINUE

    resume_condition = next((p.resume_condition for p in policies if p.resume_condition), None)
    return TerminationPolicy(name, fn, resume_condition=resume_condition, members=tuple(policies))


def all_of(*policies: TerminationPolicy) -> TerminationPolicy:
    name = "all_of(" + ",".join(p.name for p in policies) + ")"

    def fn(ctx: TermContext) -> Decision:
        decisions = [p.decide(ctx) for p in policies]
        if decisions and all(d is Decision.FINALISE_RUN for d in decisions):
            return Decision.FINALISE_RUN
        return Decision.CONTINUE

    return TerminationPolicy(name, fn, members=tuple(policies))
