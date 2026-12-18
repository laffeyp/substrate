# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The best-of-N loop as a Fragment: N drafts, a caller's validator, and a judge per round."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from substrate.trigger import PerEvent
from substrate.view.standard import KindBuffer
from ...models.model_call import ModelUsage
from ...trigger.context import Ctx
from ...trigger import Trigger
from ...topology.definition import Fragment
from ...producer.definition import Producer
from ...view.definition import View, ViewName
from ...topology.join import Join
from .contracts import Candidate, Draft, Exhausted, Solved, Verdict

_Body = Callable[[Any], AsyncIterator[Any]]


class _Kind(StrEnum):
    SEEDER = "seeder"
    DRAFTER = "drafter"
    VALIDATOR = "validator"
    JUDGE = "judge"


class _Trig(StrEnum):
    DRAFT = "draft"
    VALIDATE = "validate"
    JUDGE = "judge"


VERDICTS: View[tuple[dict[str, Any], ...]] = View(
    ViewName("verdicts"),
    lambda: KindBuffer("Verdict"),
    lambda raw: tuple(raw),
)


def _round_done(n: int) -> Join:
    return Join(on=Verdict, view=VERDICTS, key=lambda v: int(v["round"]), count=n)


def _seeder_body(n: int) -> _Body:

    async def seed(_inp: Any) -> AsyncIterator[Draft]:
        for i in range(n):
            yield Draft(round=1, slot=i, context="")

    return seed


def _select_first_judge_body(n: int, max_rounds: int) -> _Body:

    async def judge(inp: Any) -> AsyncIterator[Any]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        verdicts = list(inp.get("verdicts", [])) if hasattr(inp, "get") else []
        passing = [v for v in verdicts if v["passed"]]
        if passing:
            yield Solved(round=rnd, slot=int(passing[0]["slot"]))
        elif rnd < max_rounds:
            failures = "\n\n".join(
                f"[candidate {v['slot']}] validation failed (rc {v['returncode']})\n{v['summary']}"
                for v in verdicts
            )
            for i in range(n):
                yield Draft(round=rnd + 1, slot=i, context=failures)
        else:
            yield Exhausted(rounds=rnd)

    return judge


def best_of_n_fragment(
    *,
    n: int,
    max_rounds: int,
    draft_body: _Body,
    validate_body: _Body,
    judge_body: _Body | None = None,
    validator_emits: tuple[type[Any], ...] = (Verdict,),
    judge_emits: tuple[type[Any], ...] = (Solved, Draft, Exhausted),
    deterministic: bool = False,
    draft_input_extra: Callable[[Ctx[Draft]], dict[str, Any]] | None = None,
) -> Fragment:
    seeder: Producer[Any, Any] = Producer(
        _seeder_body(n), (Draft,), name=_Kind.SEEDER, deterministic=deterministic
    )
    drafter: Producer[Any, Any] = Producer(
        draft_body, (Candidate, ModelUsage), name=_Kind.DRAFTER, deterministic=deterministic
    )
    validator: Producer[Any, Any] = Producer(
        validate_body, validator_emits, name=_Kind.VALIDATOR, deterministic=deterministic
    )
    judge: Producer[Any, Any] = Producer(
        judge_body or _select_first_judge_body(n, max_rounds),
        judge_emits,
        name=_Kind.JUDGE,
        deterministic=deterministic,
    )

    def _draft_input(c: Ctx[Draft]) -> dict[str, Any]:
        base: dict[str, Any] = {
            "round": c.event.round,
            "slot": c.event.slot,
            "context": c.event.context,
        }
        if draft_input_extra is not None:
            base.update(draft_input_extra(c))
        return base

    draft: Trigger[Draft, Any] = Trigger(
        on=Draft,
        start=drafter,
        input=_draft_input,
        policy=PerEvent(),
        name=_Trig.DRAFT,
    )
    validate: Trigger[Candidate, Any] = Trigger(
        on=Candidate,
        start=validator,
        input=lambda c: {
            "round": c.event.round,
            "slot": c.event.slot,
            "response": c.event.response,
        },
        policy=PerEvent(),
        name=_Trig.VALIDATE,
    )
    round_done = _round_done(n)
    judge_trigger: Trigger[Verdict, Any] = Trigger(
        on=Verdict,
        start=judge,
        when=round_done.ready_in,
        input=lambda c: {
            "round": c.event.round,
            "verdicts": round_done.group_in(c),
        },
        policy=PerEvent(),
        name=_Trig.JUDGE,
    )
    return Fragment(
        producers=(seeder, drafter, validator, judge),
        views=(VERDICTS,),
        triggers=(draft, validate, judge_trigger),
    )
