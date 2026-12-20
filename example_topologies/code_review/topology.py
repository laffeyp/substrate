# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code review as a Topology: role reviewers in parallel, and a judge once a quorum critiques."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate import (
    Initial,
    Join,
    Once,
    Predicate,
    Producer,
    Topology,
    Trigger,
    all_completed,
    any_of,
    cancel_all_others,
    completed,
    kind_buffer,
    quiescence,
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder

DEFAULT_ROLES: tuple[str, ...] = ("security", "performance", "style", "correctness", "clarity")
_SUMMARY_CHARS = 200


class _Vocab(StrEnum):
    CRITIQUES = "critiques"
    ADJUDICATE = "adjudicate"


class Decision(StrEnum):
    APPROVE = "approve"
    REQUEST_CHANGES = "request-changes"
    BLOCK = "block"


class CritiquePosted(Struct, frozen=True):
    role: str
    severity: int
    summary: str
    line_refs: tuple[int, ...] = ()


class VerdictRendered(Struct, frozen=True):
    decision: str
    cited_roles: tuple[str, ...]
    n_critiques: int


class Adjudication(Struct, frozen=True):
    critiques: tuple[CritiquePosted, ...]


CRITIQUES = kind_buffer(CritiquePosted, _Vocab.CRITIQUES)


class CodeReview(Topology):
    def __init__(
        self,
        code: str,
        *,
        responders: Mapping[str, Responder],
        judge: Responder | None,
        roles: tuple[str, ...] = DEFAULT_ROLES,
        quorum: int = 3,
        deterministic: bool = True,
        slow_roles: frozenset[str] = frozenset(),
        linger_seconds: float = 0.0,
    ) -> None:
        reviewers: list[Producer[Any, Any]] = [
            Producer(
                _reviewer_factory(
                    role,
                    code,
                    responders[role],
                    wait_seconds=linger_seconds if role in slow_roles else 0.0,
                ),
                (CritiquePosted, ModelUsage),
                key=role,
                deterministic=deterministic,
            )
            for role in roles
        ]
        judge_producer: Producer[Any, Any] = Producer(
            _judge_factory(judge), (VerdictRendered, ModelUsage), deterministic=deterministic
        )
        quorum_of_critiques = Join(on=CritiquePosted, view=CRITIQUES, count=quorum)
        super().__init__(
            producers=(*reviewers, judge_producer),
            views=(CRITIQUES,),
            triggers=(
                Trigger(
                    on=CritiquePosted,
                    start=judge_producer,
                    when=Predicate(quorum_of_critiques.ready),
                    input=lambda context: Adjudication(tuple(quorum_of_critiques.group(context))),
                    policy=Once(),
                    name=_Vocab.ADJUDICATE,
                ),
            ),
            initial=tuple(Initial(reviewer, None) for reviewer in reviewers),
            termination=any_of(
                cancel_all_others(completed(judge_producer)), all_completed(), quiescence()
            ),
        )


def _reviewer_factory(
    role: str, code: str, responder: Responder, *, wait_seconds: float
) -> Callable[[None], AsyncIterator[CritiquePosted | ModelUsage]]:
    async def reviewer(_input: None) -> AsyncIterator[CritiquePosted | ModelUsage]:
        if wait_seconds > 0:
            await asyncio.sleep(wait_seconds)
        reply = await responder.respond(ModelRequest(prompt=_review_prompt(role, code)))
        yield reply.usage
        yield CritiquePosted(
            role=role, severity=_severity_of(reply.text), summary=reply.text[:_SUMMARY_CHARS]
        )

    return reviewer


def _review_prompt(role: str, code: str) -> str:
    return (
        f"You are the {role.upper()} reviewer. Review this code for {role} problems ONLY and name "
        f"the single most important {role} issue in one sentence; ignore issues outside {role}."
        f"\n{code}"
    )


def _severity_of(text: str) -> int:
    return (sum(text.encode()) % 5) + 1


def _judge_factory(
    responder: Responder | None,
) -> Callable[[Adjudication], AsyncIterator[VerdictRendered | ModelUsage]]:
    async def judge(given: Adjudication) -> AsyncIterator[VerdictRendered | ModelUsage]:
        decision = None
        if responder is not None and given.critiques:
            reply = await responder.respond(ModelRequest(prompt=_judge_prompt(given.critiques)))
            yield reply.usage
            decision = _decision_in(reply.text)
        yield VerdictRendered(
            decision=(decision or _decision_by_severity(given.critiques)).value,
            cited_roles=tuple(critique.role for critique in given.critiques),
            n_critiques=len(given.critiques),
        )

    return judge


def _judge_prompt(critiques: Sequence[CritiquePosted]) -> str:
    listed = "\n".join(f"- {critique.role}: {critique.summary}" for critique in critiques)
    return (
        "Adjudicate these code-review critiques. Name the most serious in one sentence, "
        f"then end with exactly one verdict word: block, request-changes, or approve.\n{listed}"
    )


def _decision_in(text: str) -> Decision | None:
    lowered = text.lower()
    named = [decision for decision in Decision if decision in lowered]
    return max(named, key=lowered.rfind, default=None)


def _decision_by_severity(critiques: Sequence[CritiquePosted]) -> Decision:
    highest = max((critique.severity for critique in critiques), default=0)
    if highest >= 4:
        return Decision.BLOCK
    return Decision.REQUEST_CHANGES if highest >= 2 else Decision.APPROVE
