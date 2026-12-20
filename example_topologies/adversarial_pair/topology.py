# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A writer revises an artifact after each flaw a finder names, for a set number of attempts."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from substrate import (
    Ctx,
    Initial,
    Predicate,
    Producer,
    Route,
    Slot,
    Topology,
    Trigger,
    kind_latest,
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder

_ARTIFACT_LENGTH = 200
_ISSUE_LENGTH = 120
_SEVERITIES = 3


class Artifact(Struct, frozen=True):
    text: str
    version: int


class Challenge(Struct, frozen=True):
    issue: str
    severity: int
    version: int


class Assignment(Struct, frozen=True):
    prior: Artifact | None = None
    challenge: Challenge | None = None

    @property
    def version(self) -> int:
        return 0 if self.prior is None else self.prior.version + 1


class _TriggerName(StrEnum):
    REFINE = "refine"


_LATEST_ARTIFACT = kind_latest(Artifact)
_CHALLENGE = Slot(of=Challenge)


class AdversarialPair(Topology):
    def __init__(
        self,
        *,
        writer: Responder,
        finder: Responder,
        prompts: Environment,
        max_attempts: int = 3,
        deterministic: bool = False,
    ) -> None:
        if max_attempts < 0:
            raise ValueError(f"max_attempts must be >= 0, got {max_attempts}")
        write = Producer(
            _writer(writer, prompts), (Artifact, ModelUsage), deterministic=deterministic
        )
        find = Producer(
            _finder(finder, prompts), (Challenge, ModelUsage), deterministic=deterministic
        )
        super().__init__(
            producers=(write, find),
            views=(_LATEST_ARTIFACT,),
            triggers=(
                Trigger(on=Artifact, start=find, input=lambda context: context.event),
                Trigger(
                    on=Challenge,
                    start=write,
                    when=_has_attempts_left(max_attempts),
                    input=_next_assignment,
                    name=_TriggerName.REFINE,
                ),
            ),
            routes=(Route(on=Challenge, into=_CHALLENGE, transform=lambda challenge: challenge),),
            initial=(Initial(write, Assignment()),),
        )


def _has_attempts_left(max_attempts: int) -> Predicate[Ctx[Challenge]]:
    return Predicate(lambda context: context.event.version < max_attempts)


def _next_assignment(context: Ctx[Challenge]) -> Assignment:
    return Assignment(prior=context[_LATEST_ARTIFACT], challenge=context[_CHALLENGE])


def _writer(
    responder: Responder, prompts: Environment
) -> Callable[[Assignment], AsyncIterator[ModelUsage | Artifact]]:

    async def write(assignment: Assignment) -> AsyncIterator[ModelUsage | Artifact]:
        prompt = _writing_prompt(prompts, assignment)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Artifact(text=reply.text[:_ARTIFACT_LENGTH], version=assignment.version)

    return write


def _writing_prompt(prompts: Environment, assignment: Assignment) -> str:
    if assignment.prior is None or assignment.challenge is None:
        return prompts.get_template("write.j2").render()
    return prompts.get_template("revise.j2").render(
        artifact=assignment.prior.text, flaw=assignment.challenge.issue
    )


def _finder(
    responder: Responder, prompts: Environment
) -> Callable[[Artifact], AsyncIterator[ModelUsage | Challenge]]:

    async def find(artifact: Artifact) -> AsyncIterator[ModelUsage | Challenge]:
        prompt = prompts.get_template("find.j2").render(artifact=artifact.text)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        issue = _named_issue(reply.text)
        yield Challenge(issue=issue, severity=_severity(issue), version=artifact.version)

    return find


def _named_issue(reply: str) -> str:
    lines = reply.strip().splitlines()
    return lines[0][:_ISSUE_LENGTH] if lines else "no flaw found"


def _severity(issue: str) -> int:
    return sum(issue.encode()) % _SEVERITIES + 1
