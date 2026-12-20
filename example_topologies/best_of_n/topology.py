# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Best of N as a Topology to include: N drafts, a validator for each, and a judge per round."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from msgspec import Struct, convert
from msgspec.structs import asdict

from substrate import Ctx, Join, Predicate, Producer, Topology, Trigger, kind_buffer
from substrate_language_models.model_call import ModelUsage

from .events import Candidate, Draft, Exhausted, Solved, Verdict

type Body = Callable[[Any], AsyncIterator[Any]]
type DraftInput = Callable[[Ctx[Draft]], dict[str, Any]]


class _Kind(StrEnum):
    SEEDER = "seeder"
    DRAFTER = "drafter"
    VALIDATOR = "validator"
    JUDGE = "judge"


class _TriggerName(StrEnum):
    DRAFT = "draft"
    VALIDATE = "validate"
    JUDGE = "judge"


class _ViewName(StrEnum):
    VERDICTS = "verdicts"


class JudgedRound(Struct, frozen=True):
    round: int
    verdicts: tuple[Verdict, ...]


VERDICTS = kind_buffer(Verdict, _ViewName.VERDICTS)


class BestOfN(Topology):
    def __init__(
        self,
        *,
        n: int,
        max_rounds: int,
        draft_body: Body,
        validate_body: Body,
        judge_body: Body | None = None,
        validator_emits: tuple[type[Any], ...] = (Verdict,),
        judge_emits: tuple[type[Any], ...] = (Solved, Draft, Exhausted),
        deterministic: bool = False,
        draft_input_extra: DraftInput | None = None,
    ) -> None:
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
        whole_round = Join(on=Verdict, view=VERDICTS, key=lambda verdict: verdict["round"], count=n)
        super().__init__(
            producers=(seeder, drafter, validator, judge),
            views=(VERDICTS,),
            triggers=(
                Trigger(
                    on=Draft,
                    start=drafter,
                    input=_draft_input(draft_input_extra),
                    name=_TriggerName.DRAFT,
                ),
                Trigger(
                    on=Candidate,
                    start=validator,
                    input=lambda context: asdict(context.event),
                    name=_TriggerName.VALIDATE,
                ),
                Trigger(
                    on=Verdict,
                    start=judge,
                    when=Predicate(whole_round.ready),
                    input=lambda context: {
                        "round": context.event.round,
                        "verdicts": whole_round.group(context),
                    },
                    name=_TriggerName.JUDGE,
                ),
            ),
        )


def decide_round(
    judged: JudgedRound, *, n: int, max_rounds: int, told: Callable[[Verdict], str]
) -> tuple[Solved | Draft | Exhausted, ...]:
    winner = next((verdict for verdict in judged.verdicts if verdict.passed), None)
    if winner is not None:
        return (Solved(round=judged.round, slot=winner.slot),)
    if judged.round >= max_rounds:
        return (Exhausted(rounds=judged.round),)
    failures = "\n\n".join(told(verdict) for verdict in judged.verdicts)
    return tuple(Draft(round=judged.round + 1, slot=slot, context=failures) for slot in range(n))


def _draft_input(extra: DraftInput | None) -> DraftInput:
    if extra is None:
        return lambda context: asdict(context.event)
    return lambda context: {**asdict(context.event), **extra(context)}


def _seeder_body(n: int) -> Callable[[None], AsyncIterator[Draft]]:
    async def seed(_input: None) -> AsyncIterator[Draft]:
        for slot in range(n):
            yield Draft(round=1, slot=slot, context="")

    return seed


def _select_first_judge_body(n: int, max_rounds: int) -> Body:
    async def judge(given: dict[str, object]) -> AsyncIterator[Solved | Draft | Exhausted]:
        judged = convert(given, JudgedRound)
        for decided in decide_round(judged, n=n, max_rounds=max_rounds, told=_failed_validation):
            yield decided

    return judge


def _failed_validation(verdict: Verdict) -> str:
    return (
        f"[candidate {verdict.slot}] validation failed (rc {verdict.returncode})\n{verdict.summary}"
    )
