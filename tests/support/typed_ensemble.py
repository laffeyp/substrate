# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A typed ensemble topology: members answer, and a judge picks one at a quorum."""

from __future__ import annotations

from collections.abc import AsyncIterator, Mapping

from msgspec import Struct

from substrate.termination.recipes import all_completed, any_of, cancel_all_others
from substrate_language_models.model_call import ModelRequest, Responder
from substrate.predicate.predicate import completed
from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, Trigger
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
    name: str, question: str, responder: Responder, *, deterministic: bool
) -> Producer[None, Candidate]:
    async def answer(_: None, /) -> AsyncIterator[Candidate]:
        yield Candidate(
            member=name, answer=(await responder.respond(ModelRequest(prompt=question))).text
        )

    return Producer(answer, (Candidate,), key=name, deterministic=deterministic)


def adjudicator(
    question: str, responder: Responder, *, deterministic: bool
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


def ensemble_declared(
    question: str,
    *,
    members: Mapping[str, Responder],
    judge: Responder,
    quorum: int = 3,
    deterministic: bool = True,
) -> Topology:
    ms = tuple(member(n, question, r, deterministic=deterministic) for n, r in members.items())
    adj = adjudicator(question, judge, deterministic=deterministic)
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
