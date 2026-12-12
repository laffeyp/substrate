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

from substrate.kernel.trigger import Once
from substrate.termination import all_completed, any_of, cancel_all_others
from substrate.kernel.termination import quiescence
from substrate.views import KindBuffer
from ...agents.model_call import Responder, ModelRequest, ModelUsage
from ...kernel.topology import Initial, Topology
from ...kernel.producer import Producer
from ...kernel.trigger import Trigger
from ...kernel.view import View
from ...kernel.names import ViewName
from ...predicates import completed
from ...joins import Join

# A Producer body: the `start` async-generator the kernel drives. The declaration's `Body`
# Protocol is positional-only, so a body whose single parameter is named `_input` still matches
# (design review r3, "The Producer Protocol"). The kind derives from the body's own name.
_Body = Callable[[Any], AsyncIterator[Any]]

DEFAULT_ROLES: tuple[str, ...] = ("security", "performance", "style", "correctness", "clarity")


class _Vocab(StrEnum):
    """The two names this topology pins to a closed enum because they are a contract on the record,
    not a derived name: the Bus-view every CritiquePosted lands in (`critiques`, read by the judge
    Trigger's predicate and input) and the adjudication Trigger id (`adjudicate` — `test_graph` and
    `test_code_review_topology` assert it on the record). The reviewer kinds (`reviewer-<role>`) and
    the judge kind derive from the bodies, so they are not here."""

    CRITIQUES = "critiques"
    ADJUDICATE = "adjudicate"


# A Bus-view over every CritiquePosted, decoded as the raw payload tuple (identity) so the judge's
# input carries the same `[{role, severity, summary, ...}, ...]` dicts the builder form handed it —
# the judge body indexes them as dicts. The name pins to `critiques` (enum, not an author literal).
CRITIQUES: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.CRITIQUES.value),
    lambda: KindBuffer("CritiquePosted"),
    lambda raw: tuple(raw),
)


class CritiquePosted(Struct, frozen=True):
    role: str
    severity: int  # 1 (nit) .. 5 (blocker)
    summary: str
    line_refs: tuple[int, ...] = ()


class VerdictRendered(Struct, frozen=True):
    decision: str  # "approve" | "request-changes" | "block"
    cited_roles: tuple[str, ...]  # the roles whose critiques grounded the decision
    n_critiques: int  # how many critiques were on the bus when the judge fired


def _severity_of(text: str) -> int:
    # deterministic 1..5 derived from the critique text (so CI severities are reproducible).
    return (sum(text.encode()) % 5) + 1


def _reviewer_factory(
    role: str, code: str, responder: Responder, linger_seconds: float = 0.0
) -> _Body:
    async def reviewer(_input: Any) -> AsyncIterator[CritiquePosted | ModelUsage]:
        # A lingering reviewer (linger_seconds > 0) sleeps BEFORE yielding, so it is still
        # running — and has NOT contributed a critique to the quorum — when the fast quorum
        # fires the judge. That makes it a live victim for cancel-all-others on the judge's
        # completion, which is the cancellation this topology demonstrates on its own record.
        if linger_seconds > 0:
            await asyncio.sleep(linger_seconds)
        # role-SPECIFIC steering: "report the worst issue" made every reviewer latch onto the single
        # most glaring bug (SQLi, a div-by-zero) regardless of role — no divergence, the whole point
        # of a multi-role panel lost. Constrain each reviewer to its OWN lens so the panel genuinely
        # diverges (security finds the injection, performance the O(n²), style the naming, ...).
        reply = await responder.respond(
            ModelRequest(
                prompt=f"You are the {role.upper()} reviewer. Review this code for {role} problems ONLY and name "
                f"the single most important {role} issue in one sentence; ignore issues outside {role}.\n{code}"
            )
        )
        text, usage = reply.text, reply.usage
        yield usage  # every model call metered onto the record so the panel is assayable
        yield CritiquePosted(role=role, severity=_severity_of(text), summary=text[:200])

    return reviewer


_DECISIONS = ("approve", "request-changes", "block")


def _decision_in(text: str) -> str | None:
    """The verdict word the judge's reply ends on: the decision whose last mention comes latest."""
    low = text.lower()
    found = [(low.rfind(d), d) for d in _DECISIONS if d in low]
    return max(found)[1] if found else None


def _judge_factory(responder: Responder) -> _Body:
    async def judge(inp: Any) -> AsyncIterator[VerdictRendered | ModelUsage]:
        # inp carries the accumulated critiques (the input_builder reads the Bus-view buffer).
        crits = inp.get("critiques", []) if hasattr(inp, "get") else []
        roles = tuple(c["role"] for c in crits)
        max_sev = max((int(c["severity"]) for c in crits), default=0)
        # the judge adjudicates: in CI the decision is a deterministic function of the critiques'
        # severities; in the walkthrough the real model reads the critique summaries and names the
        # verdict. the model's reply used to be discarded and the severity rule
        # decided anyway, and severity is a hash of the critique text, so the walkthrough verdict
        # was noise. The rule now decides only when no model ran or its reply named no verdict.
        model_decision = None
        if responder is not None and roles:
            # the judge must see the critique CONTENT to adjudicate, not just the role names.
            reply = await responder.respond(
                ModelRequest(
                    prompt="Adjudicate these code-review critiques. Name the most serious in one sentence, "
                    "then end with exactly one verdict word: block, request-changes, or approve.\n"
                    + "\n".join(f"- {c['role']}: {c.get('summary', '')}" for c in crits)
                )
            )
            text, usage = reply.text, reply.usage
            yield usage  # metered onto the record (C-7)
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
    """Build the code-review topology as a frozen typed `Topology` declaration (design review r3
    "Topology construction"). `responders` maps role -> its reviewer Responder; `judge` is the
    adjudicating Responder. `quorum` is the Bus-view threshold (≥K critiques) that fires the judge.
    `deterministic` flags the Producer kinds for Level-3(a) replay (True in CI; False in the
    walkthrough since a real LLM is not author-deterministic).

    Names derive from the code — each reviewer's kind is `reviewer-<role>` (its body `reviewer`
    plus `key=role`), the judge's is `judge` (its body) — except the two that are a contract on the
    record, which pin to the `_Vocab` enum: the `critiques` View and the `adjudicate` Trigger.

    `slow_roles` names reviewers that LINGER (sleep `linger_seconds` before yielding their
    critique). With a quorum of fast reviewers, the judge fires and completes while the lingerers
    are still running, so cancel-all-others has real victims — substrate.ProducerCancelled lands
    for each lingerer, demonstrating the cancellation facet on this topology's own log.
    """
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
        # the Bus-view predicate gates on the critique count — the "≥ quorum critiques in" fan-in.
        when=critiques_in.ready_in,
        input=lambda c: {"critiques": critiques_in.group_in(c)},
        policy=Once(),  # exactly one adjudication
        name=_Vocab.ADJUDICATE,
    )
    return Topology(
        producers=(*reviewers, judge_producer),
        views=(CRITIQUES,),
        triggers=(adjudicate,),
        initial=tuple(Initial(r, None) for r in reviewers),
        # cancel the still-running reviewers when the judge completes; all_completed then finalises
        # once every started Producer has ENDED. VERIFIED semantics (and by running — review #16):
        # TermContext.completed == ended_total, which counts substrate.ProducerCompleted,
        # ProducerFailed AND ProducerCancelled IDENTICALLY as "ended". So all_completed (quiescent ∧
        # running==0 ∧ completed>=started) ALREADY finalises the failure path: if reviewers FAIL
        # before emitting (a model is unavailable) the quorum may be unreachable and the judge never
        # fires, but every reviewer still ENDS, so running==0 and all_completed finalises — no hang.
        # quiescence is a DEFENSIVE backstop, REDUNDANT with all_completed for the failure path; its
        # one non-redundant role is the zero-started-Producer case (where all_completed's started>0
        # guard fails). The ONE genuine liveness gap NEITHER policy closes is a Producer stuck
        # RUNNING forever (inflight never decrements → running never 0); v1.0 does not force-finalise
        # that — liveness there rests on the model adapter timeout (OllamaResponder 120s → raises →
        # ProducerFailed → ends → finalises). In CI (finite DeterministicResponder) it cannot arise.
        # Quiescence has no timer and no Trigger WallClock cooldown, so it does NOT demote the
        # record's replay ceiling below 3a. Kept for the defensive zero-Producer guard.
        termination=any_of(
            cancel_all_others(completed(judge_producer)),
            all_completed(),
            quiescence(),
        ),
    )
