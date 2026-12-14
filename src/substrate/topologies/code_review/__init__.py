# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code review topology — N-LLM ensemble with role-distinct system prompts (Sprint 130).

Five reviewer Producers (security, performance, style, correctness, clarity) stream
critiques in parallel; a Bus-view Predicate ("≥ quorum critiques") fires a single judge
Producer (Once) that renders a verdict grounded in the critiques it saw; on the judge's
completion, cancel-all-others cancels any reviewers still running; all-completed finalises.

This is R-1's ensemble+adjudicator shape with role differentiation: the members are no longer
interchangeable candidates answering one question, they are role-specialized reviewers, and
the adjudicator is a judge that renders a typed decision citing the roles that critiqued.

Dual-mode (the §8 discipline): hand each reviewer a DeterministicResponder (CI — proves the
wiring; every kind flagged deterministic so the record's replay ceiling stays "3a") or a real
local LLM per role (walkthrough — proves the role-distinct critique claim). The cancellation
facet is demonstrated on the topology's OWN record: designate `slow_roles` that linger before
yielding, so when the fast quorum fires the judge, the lingerers are still running and become
real victims for cancel-all-others (substrate.ProducerCancelled lands for each).
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.trigger import Once
from substrate.termination.recipes import all_completed, any_of, cancel_all_others
from substrate.termination.policy import quiescence
from substrate.view.standard import KindBuffer
from ...models.model_call import Responder, ModelRequest, ModelUsage
from ...topology.definition import Initial, Topology
from ...producer.definition import Producer
from ...trigger import Trigger
from ...view.definition import View
from ..._support.names import ViewName
from ...predicate.definition import completed
from ...topology.join import Join

_Body = Callable[[Any], AsyncIterator[Any]]

DEFAULT_ROLES: tuple[str, ...] = ("security", "performance", "style", "correctness", "clarity")


class _Vocab(StrEnum):
    CRITIQUES = "critiques"
    ADJUDICATE = "adjudicate"


CRITIQUES: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.CRITIQUES.value),
    lambda: KindBuffer("CritiquePosted"),
    lambda raw: tuple(raw),
)


class CritiquePosted(Struct, frozen=True):
    role: str
    severity: int
    summary: str
    line_refs: tuple[int, ...] = ()


class VerdictRendered(Struct, frozen=True):
    decision: str
    cited_roles: tuple[str, ...]
    n_critiques: int


def _severity_of(text: str) -> int:
    return (sum(text.encode()) % 5) + 1


def _reviewer_factory(
    role: str, code: str, responder: Responder, linger_seconds: float = 0.0
) -> _Body:
    async def reviewer(_input: Any) -> AsyncIterator[CritiquePosted | ModelUsage]:
        if linger_seconds > 0:
            await asyncio.sleep(linger_seconds)
        reply = await responder.respond(
            ModelRequest(
                prompt=f"You are the {role.upper()} reviewer. Review this code for {role} problems ONLY and name "
                f"the single most important {role} issue in one sentence; ignore issues outside {role}.\n{code}"
            )
        )
        text, usage = reply.text, reply.usage
        yield usage
        yield CritiquePosted(role=role, severity=_severity_of(text), summary=text[:200])

    return reviewer


_DECISIONS = ("approve", "request-changes", "block")


def _decision_in(text: str) -> str | None:
    low = text.lower()
    found = [(low.rfind(d), d) for d in _DECISIONS if d in low]
    return max(found)[1] if found else None


def _judge_factory(responder: Responder) -> _Body:
    async def judge(inp: Any) -> AsyncIterator[VerdictRendered | ModelUsage]:
        crits = inp.get("critiques", []) if hasattr(inp, "get") else []
        roles = tuple(c["role"] for c in crits)
        max_sev = max((int(c["severity"]) for c in crits), default=0)
        model_decision = None
        if responder is not None and roles:
            reply = await responder.respond(
                ModelRequest(
                    prompt="Adjudicate these code-review critiques. Name the most serious in one sentence, "
                    "then end with exactly one verdict word: block, request-changes, or approve.\n"
                    + "\n".join(f"- {c['role']}: {c.get('summary', '')}" for c in crits)
                )
            )
            text, usage = reply.text, reply.usage
            yield usage
            model_decision = _decision_in(text)
        decision = model_decision or (
            "block" if max_sev >= 4 else "request-changes" if max_sev >= 2 else "approve"
        )
        yield VerdictRendered(decision=decision, cited_roles=roles, n_critiques=len(crits))

    return judge


def code_review_topology(
    code: str,
    *,
    responders: Mapping[str, Responder],
    judge: Responder,
    roles: tuple[str, ...] = DEFAULT_ROLES,
    quorum: int = 3,
    deterministic: bool = True,
    slow_roles: frozenset[str] = frozenset(),
    linger_seconds: float = 0.0,
) -> Topology:
    reviewers: list[Producer[Any, Any]] = [
        Producer(
            _reviewer_factory(
                role, code, responders[role], linger_seconds if role in slow_roles else 0.0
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
    critiques_in = Join(on=CritiquePosted, view=CRITIQUES, count=quorum)
    adjudicate: Trigger[CritiquePosted, Any] = Trigger(
        on=CritiquePosted,
        start=judge_producer,
        when=critiques_in.ready_in,
        input=lambda c: {"critiques": critiques_in.group_in(c)},
        policy=Once(),
        name=_Vocab.ADJUDICATE,
    )
    return Topology(
        producers=(*reviewers, judge_producer),
        views=(CRITIQUES,),
        triggers=(adjudicate,),
        initial=tuple(Initial(r, None) for r in reviewers),
        termination=any_of(
            cancel_all_others(completed(judge_producer)),
            all_completed(),
            quiescence(),
        ),
    )
