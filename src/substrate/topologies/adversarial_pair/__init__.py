# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Adversarial pair topology — writer vs vulnerability-finder, bounded refinement (Wave 13).

A writer Producer emits an artifact; a vulnerability-finder Producer (fired on each artifact)
emits a typed Challenge; a Route stages the challenge into the writer's NEXT instantiation, which
revises to address it — a refinement loop bounded by an attempt-count predicate. The adversarial
pressure (find the weakness, then fix it) is INSTRUMENTED by the finder + the bounded loop, not
prescribed in a prompt. The precursor's GAN / red-team shape; in substrate it is the pair_coding
route-into-next-instantiation pattern with an adversarial second role and a bounded loop.

CI: deterministic stand-ins (the wiring runs reproducibly, Level-2 replayable). Walkthrough: a
real writer model and a real finder model.

Stage 5 of the substrate refactor: `adversarial_pair_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
No author string names a part: the writer/finder kinds derive from their bodies
(`write`, `find`); the two Triggers derive as `find-on-artifact` and `write-on-challenge`; the
artifacts View derives as `kind-buffer-artifact`; the challenge Route derives as
`challenge-on-challenge`. The one name that IS a contract — the staged slot the writer reads — pins
to the closed `_Vocab` enum (`challenge`). The events are byte-identical to the pre-conversion
builder's under a committed derived-name map (only the derived names and `fingerprint.qualname`
differ).
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.kernel.trigger import PerEvent
from substrate.kernel.termination import quiescence
from ...agents.model_call import Responder, ModelRequest
from ...kernel.trigger import Ctx, Trigger
from ...kernel.topology import Initial, Topology
from ...kernel.producer import Producer
from ...kernel.route import Route, Slot
from ...views import kind_buffer

_Body = Callable[[Any], AsyncIterator[Any]]


class Artifact(Struct, frozen=True):
    text: str
    version: int


class Challenge(Struct, frozen=True):
    issue: str
    severity: int
    version: int


class _Vocab(StrEnum):
    """The one pinned name — the staged slot the writer reads. The Route stages the challenge into
    this slot and the refine Trigger's input reads it back (`c[CHALLENGE_SLOT]`), so the slot name
    is a contract on the record and across the two callbacks, and pins to a closed enum rather than
    derive. The refine Trigger id is pinned too, because the CI structural test reads it by that
    name (`trigger_id == "refine"`). The rest (writer/finder kinds, the to-finder Trigger, Route id,
    View name) derive, since no reader names them."""

    SLOT_CHALLENGE = "challenge"
    REFINE = "refine"


# The staged challenge the writer revises against: a Route stages `{issue, severity}` here and the
# refine Trigger reads it as the next writer instantiation's `challenge` input. `of=dict` so the
# staged value decodes back to the plain dict the writer body indexes with `.get("issue")` — the
# same shape the builder form staged. The name pins to `challenge` (enum, not an author literal).
CHALLENGE_SLOT: Slot[dict[str, Any]] = Slot(of=dict, name=_Vocab.SLOT_CHALLENGE.value)

# The artifacts so far — the refine loop reads the latest to revise it against the challenge. The
# name derives from the kind (`kind-buffer-artifact`); only this module reads it, by the View
# object, so it is not a cross-module contract and need not pin.
ARTIFACTS = kind_buffer(Artifact)


def _writer_body(responder: Responder) -> _Body:
    async def write(inp: Any) -> AsyncIterator[Artifact]:
        version = int(inp.get("version", 0)) if hasattr(inp, "get") else 0
        challenge: Any = inp.get("challenge") if hasattr(inp, "get") else None
        prior = str(inp.get("prior", "")) if hasattr(inp, "get") else ""
        if version == 0:
            prompt = "Write a short artifact (a few sentences)."
        else:
            issue = challenge.get("issue") if hasattr(challenge, "get") else challenge
            # revise the PRIOR artifact against the REAL flaw the finder named.
            prompt = (
                f"Here is an artifact:\n{prior}\n\nA reviewer found this flaw: {issue}\n"
                "Revise the artifact to fix it; reply with only the revised artifact."
            )
        text = (await responder.respond(ModelRequest(prompt=prompt))).text
        yield Artifact(text=text[:200], version=version)

    return write


def _finder_body(responder: Responder) -> _Body:
    async def find(inp: Any) -> AsyncIterator[Challenge]:
        version = int(inp.get("version", 0)) if hasattr(inp, "get") else 0
        text = str(inp.get("artifact", "")) if hasattr(inp, "get") else ""
        # the finder OWNS the finding: it emits the model's REAL vulnerability as the Challenge, not
        # a templated placeholder, so the writer revises against an actual flaw (not "issue@vN").
        finding = (
            await responder.respond(
                ModelRequest(
                    prompt=f"Name the single worst flaw in this artifact in one short sentence:\n{text}"
                )
            )
        ).text
        finding = finding.strip().splitlines()[0][:120] if finding.strip() else "no flaw found"
        severity = (sum(finding.encode()) % 3) + 1  # a deterministic projection of the real finding
        yield Challenge(issue=finding, severity=severity, version=version)

    return find


def adversarial_pair_topology(
    *,
    writer_model: Responder | None = None,
    finder_model: Responder | None = None,
    max_attempts: int = 3,
    deterministic: bool = True,
    walkthrough: bool = False,
) -> Topology:
    """Build the adversarial-pair topology as a frozen `Topology`. The writer drafts; the finder
    challenges each draft; a bounded loop (`max_attempts`) refines the writer against the staged
    challenge. CI uses deterministic stand-ins. Produces `max_attempts + 1` artifacts (v0..v_max)
    and `max_attempts` refinements; the loop stops when a challenge's version reaches the attempt
    cap."""

    from ...agents.deterministic_responder import DeterministicResponder
    from ...agents.ollama.responder import OllamaResponder

    if walkthrough:
        writer = writer_model or OllamaResponder(
            "llama3.2:1b", system="You write a short artifact."
        )
        finder = finder_model or OllamaResponder("llama3.2:1b", system="You find one flaw.")
    else:
        writer = writer_model or DeterministicResponder(seed=1)
        finder = finder_model or DeterministicResponder(seed=2)

    # the writer's kind derives from its body `write`; the finder's from `find`.
    writer_producer: Producer[Any, Artifact] = Producer(
        _writer_body(writer), (Artifact,), deterministic=deterministic
    )
    finder_producer: Producer[Any, Challenge] = Producer(
        _finder_body(finder), (Challenge,), deterministic=deterministic
    )

    # each artifact is challenged by the finder (the adversary reads the draft): id
    # `find-on-artifact`.
    to_finder: Trigger[Artifact, Any] = Trigger(
        on=Artifact,
        start=finder_producer,
        input=lambda c: {"artifact": c.event.text, "version": int(c.event.version)},
        policy=PerEvent(),
    )
    # stage the challenge into the writer's next instantiation (recorded as InjectionApplied): id
    # `challenge-on-challenge`.
    stage_challenge: Route[Challenge, dict[str, Any]] = Route(
        on=Challenge,
        into=CHALLENGE_SLOT,
        transform=lambda ev: {"issue": ev.issue, "severity": ev.severity},
    )
    # the bounded refinement loop: revise the writer against the challenge until the attempt cap —
    # the predicate gates the recursion, so it cannot run away. Id pinned to `refine` because the
    # CI structural test reads it by that name.
    refine: Trigger[Challenge, Any] = Trigger(
        on=Challenge,
        start=writer_producer,
        when=lambda c: int(c.event.version) < max_attempts,
        input=_refine_input,
        policy=PerEvent(),
        name=_Vocab.REFINE,
    )

    return Topology(
        producers=(writer_producer, finder_producer),
        views=(ARTIFACTS,),
        triggers=(to_finder, refine),
        routes=(stage_challenge,),
        initial=(Initial(writer_producer, {"version": 0, "challenge": None}),),
        termination=quiescence(),
    )


def _refine_input(c: Ctx[Challenge]) -> dict[str, Any]:
    artifacts = c[ARTIFACTS]
    return {
        "version": int(c.event.version) + 1,
        "challenge": c[CHALLENGE_SLOT],
        "prior": artifacts[-1].text if artifacts else "",
    }
