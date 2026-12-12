# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""R-1 ensemble, written as a frozen typed ``Topology`` declaration (refactor sequence stage 3).

The same wiring as ``r1_ensemble.ensemble_topology`` — N candidate Producers stream answers to
one question; a Bus-view Predicate ("≥ K candidates") fires a single adjudicator Once; on the
adjudicator's completion, cancel-all-others cancels the lingering candidates; all-completed
finalises — expressed as a value built from the ``substrate.declaration`` pieces. It runs on the
existing ``Runtime`` unchanged (``Runtime`` drives it through ``Topology.to_registration()``)
and, under the Golden Master comparator with the derived-name map, produces events equal to the
original. No Producer, View or Trigger here has a name typed by its author: the adjudicator's kind
is ``adjudicate`` (its body function), each member's is ``answer-<name>`` (body plus ``key``), the
View is ``kind-buffer-candidate`` (its type), and the Trigger is ``adjudicate-on-candidate``.

This lives beside ``r1_ensemble`` (nothing above the declaration pieces changed); the shipped
topology and its committed record are untouched.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Mapping

from msgspec import Struct

from substrate.kernel.trigger import Once
from substrate.termination import all_completed, any_of, cancel_all_others
from ...agents.model_call import Responder, ModelRequest
from ...kernel.topology import Initial, Topology
from ...kernel.producer import Producer
from ...kernel.trigger import Trigger
from ...predicates import completed
from ...views import kind_buffer


class Candidate(Struct, frozen=True):
    member: str
    answer: str


class Verdict(Struct, frozen=True):
    chosen: str
    answer: str


class Adjudicate(Struct, frozen=True):
    """The adjudicator's typed input: the candidates gathered so far. The input mapping builds
    it from the Bus-view, and the body reads a typed tuple — no ``inp.get(...) if hasattr``
    dance."""

    candidates: tuple[Candidate, ...]


def member(
    name: str, question: str, responder: Responder, deterministic: bool
) -> Producer[None, Candidate]:
    async def answer(_: None, /) -> AsyncIterator[Candidate]:
        yield Candidate(
            member=name, answer=(await responder.respond(ModelRequest(prompt=question))).text
        )

    return Producer(answer, (Candidate,), key=name, deterministic=deterministic)


def adjudicator(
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


def ensemble_declared(
    question: str,
    *,
    members: Mapping[str, Responder],
    judge: Responder,
    quorum: int = 3,
    deterministic: bool = True,
) -> Topology:
    """The R-1 ensemble as a frozen declaration. ``members`` maps member-name -> its Responder;
    ``judge`` is the adjudicating Responder; ``quorum`` is the ≥K-answers threshold."""
    ms = tuple(member(n, question, r, deterministic) for n, r in members.items())
    adj = adjudicator(question, judge, deterministic)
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
