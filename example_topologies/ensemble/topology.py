# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology whose members answer one question at once, until an adjudicator picks an answer."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Mapping

from jinja2 import Environment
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
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder


class Candidate(Struct, frozen=True):
    member: str
    answer: str


class Verdict(Struct, frozen=True):
    chosen: str
    answer: str


class Adjudicate(Struct, frozen=True):
    candidates: tuple[Candidate, ...]


CANDIDATES = kind_buffer(Candidate)


def _member(
    name: str, question: str, responder: Responder, *, linger_seconds: float, deterministic: bool
) -> Producer[None, Candidate | ModelUsage]:
    async def answer(_: None, /) -> AsyncIterator[Candidate | ModelUsage]:
        await asyncio.sleep(linger_seconds)
        reply = await responder.respond(ModelRequest(prompt=question))
        yield reply.usage
        yield Candidate(member=name, answer=reply.text)

    return Producer(answer, (Candidate, ModelUsage), key=name, deterministic=deterministic)


def _adjudicator(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[Adjudicate, Verdict | ModelUsage]:
    async def adjudicate(given: Adjudicate, /) -> AsyncIterator[Verdict | ModelUsage]:
        prompt = prompts.get_template("adjudicate.j2").render(
            question=question, candidates=given.candidates
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        named = (candidate for candidate in given.candidates if candidate.member in reply.text)
        chosen = next(named, given.candidates[0])
        yield Verdict(chosen=chosen.member, answer=chosen.answer)

    return Producer(adjudicate, (Verdict, ModelUsage), deterministic=deterministic)


class Ensemble(Topology):
    def __init__(
        self,
        question: str,
        *,
        members: Mapping[str, Responder],
        adjudicator: Responder,
        prompts: Environment,
        quorum: int = 3,
        slow_members: frozenset[str] = frozenset(),
        linger_seconds: float = 0.0,
        deterministic: bool = False,
    ) -> None:
        if quorum > len(members):
            raise ValueError(f"quorum must be <= {len(members)} members, got {quorum}")
        answering = tuple(
            _member(
                name,
                question,
                responder,
                linger_seconds=linger_seconds if name in slow_members else 0.0,
                deterministic=deterministic,
            )
            for name, responder in members.items()
        )
        adjudicating = _adjudicator(question, adjudicator, prompts, deterministic=deterministic)
        quorum_met = Join(on=Candidate, view=CANDIDATES, count=quorum)
        super().__init__(
            producers=(*answering, adjudicating),
            views=(CANDIDATES,),
            triggers=(
                Trigger(
                    on=Candidate,
                    start=adjudicating,
                    when=Predicate(quorum_met.ready),
                    input=lambda context: Adjudicate(context[CANDIDATES]),
                    policy=Once(),
                ),
            ),
            initial=tuple(Initial(member, None) for member in answering),
            termination=any_of(cancel_all_others(completed(adjudicating)), all_completed()),
        )
