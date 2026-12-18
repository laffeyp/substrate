# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reference topology for an ensemble: members answer at once and an adjudicator picks one."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Mapping

from msgspec import Struct

from substrate.trigger import Once
from substrate.termination.recipes import all_completed, any_of, cancel_all_others
from substrate.models.model_call import Responder, ModelRequest
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.predicate.definition import completed
from substrate.view.standard import kind_buffer


class Candidate(Struct, frozen=True):
    member: str
    answer: str


class Verdict(Struct, frozen=True):
    chosen: str
    answer: str


class Adjudicate(Struct, frozen=True):
    candidates: tuple[Candidate, ...]


def member(
    name: str,
    question: str,
    responder: Responder,
    deterministic: bool,
    linger_seconds: float,
) -> Producer[None, Candidate]:

    async def answer(_: None, /) -> AsyncIterator[Candidate]:
        if linger_seconds > 0:
            await asyncio.sleep(linger_seconds)
        yield Candidate(
            member=name, answer=(await responder.respond(ModelRequest(prompt=question))).text
        )

    return Producer(answer, (Candidate,), key=name, deterministic=deterministic)


def make_adjudicator(
    question: str, responder: Responder, deterministic: bool
) -> Producer[Adjudicate, Verdict]:

    async def adjudicate(inp: Adjudicate, /) -> AsyncIterator[Verdict]:
        listing = "\n".join(f"{c.member}: {c.answer}" for c in inp.candidates)
        prompt = (
            f"Question: {question}\nCandidate answers:\n{listing}\n"
            "Which member is best? Reply with just the member name."
        )
        choice = (await responder.respond(ModelRequest(prompt=prompt))).text.strip()
        chosen = next((c for c in inp.candidates if c.member in choice), inp.candidates[0])
        yield Verdict(chosen=chosen.member, answer=chosen.answer)

    return Producer(adjudicate, (Verdict,), deterministic=deterministic)


def ensemble_topology(
    question: str,
    *,
    members: Mapping[str, Responder],
    adjudicator: Responder,
    quorum: int = 3,
    deterministic: bool = True,
    slow_members: frozenset[str] = frozenset(),
    linger_seconds: float = 0.0,
) -> Topology:
    ms = tuple(
        member(
            n,
            question,
            r,
            deterministic,
            linger_seconds if n in slow_members else 0.0,
        )
        for n, r in members.items()
    )
    adj = make_adjudicator(question, adjudicator, deterministic)
    candidates = kind_buffer(Candidate)
    return Topology(
        producers=(*ms, adj),
        views=(candidates,),
        triggers=(
            Trigger(
                on=Candidate,
                start=adj,
                when=lambda c: len(c[candidates]) >= quorum,
                input=lambda c: Adjudicate(c[candidates]),
                policy=Once(),
            ),
        ),
        initial=tuple(Initial(m, None) for m in ms),
        termination=any_of(cancel_all_others(completed(adj)), all_completed()),
    )
