# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that drafts an answer N times, verifies each draft, and corrects until one passes."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable

from jinja2 import Environment
from msgspec import convert

from substrate import Initial, Topology, any_of, on_failure, quiescence, threshold_count
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
from substrate.topologies.best_of_n import Candidate, Draft, Verdict, best_of_n_topology

from .verification import Verify


def _draft_failed(given: dict[str, object], error: Exception) -> Candidate:
    asked = convert(given, Draft)
    response = f"(draft failed: {type(error).__name__})"
    return Candidate(round=asked.round, slot=asked.slot, response=response)


def _draft_by_model(
    task: str, drafter: Responder, prompts: Environment
) -> Callable[[dict[str, object]], AsyncIterator[Candidate | ModelUsage]]:
    async def draft(given: dict[str, object]) -> AsyncIterator[Candidate | ModelUsage]:
        asked = convert(given, Draft)
        prompt = prompts.get_template("draft.j2").render(task=task, context=asked.context)
        reply = await drafter.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Candidate(round=asked.round, slot=asked.slot, response=reply.text)

    return on_failure(draft, emit=_draft_failed)


class BestOfNVerified(Topology):
    def __init__(
        self,
        task: str,
        *,
        drafter: Responder,
        verify: Verify,
        prompts: Environment,
        n: int = 3,
        max_rounds: int = 2,
        deterministic: bool = False,
    ) -> None:
        if n < 1:
            raise ValueError(f"n must be >= 1, got {n}")
        loop = best_of_n_topology(
            n=n,
            max_rounds=max_rounds,
            draft_body=_draft_by_model(task, drafter, prompts),
            validate_body=verify(task),
            validator_emits=(Verdict, ModelUsage),
            deterministic=deterministic,
        )
        seeder = loop.producers[0]
        super().__init__(
            includes=(loop,),
            initial=(Initial(seeder, None),),
            termination=any_of(
                threshold_count("Solved", 1), threshold_count("Exhausted", 1), quiescence()
            ),
        )
