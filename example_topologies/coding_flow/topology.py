# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Models draft the files of a task, a gate tests each draft, and a failed round is corrected."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Mapping, Sequence

from msgspec import convert

from example_topologies.best_of_n import (
    BestOfN,
    Body,
    Candidate,
    Draft,
    Exhausted,
    JudgedRound,
    Solved,
    Verdict,
    decide_round,
)
from substrate import Initial, Topology, any_of, on_failure, quiescence, threshold_count
from substrate.utils import describe_error
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
from substrate_language_models.ollama.responder import OllamaResponder

from .gate import parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task


class CodingFlow(Topology):
    def __init__(
        self,
        task: CodingTask | None = None,
        *,
        responders: Sequence[Responder],
        n: int = 3,
        max_rounds: int = 2,
        timeout: float = 60.0,
        environment: Mapping[str, str] | None = None,
        deterministic: bool = False,
    ) -> None:
        job = kvstore_task() if task is None else task
        rounds = BestOfN(
            n=n,
            max_rounds=max_rounds,
            draft_body=_drafter_body(job, responders),
            validate_body=_validator_body(job, timeout, environment),
            judge_body=_judge_body(n, max_rounds),
            deterministic=deterministic,
        )
        super().__init__(
            includes=(rounds,),
            initial=(Initial(rounds.producers[0], None),),
            termination=any_of(
                threshold_count(Solved.__name__, 1),
                threshold_count(Exhausted.__name__, 1),
                quiescence(),
            ),
        )


def _drafter_body(task: CodingTask, responders: Sequence[Responder]) -> Body:
    async def draft(given: dict[str, object]) -> AsyncIterator[Candidate | ModelUsage]:
        asked = convert(given, Draft)
        responder = responders[asked.slot % len(responders)]
        reply = await responder.respond(ModelRequest(prompt=_prompt(task, asked.context)))
        yield reply.usage
        yield Candidate(round=asked.round, slot=asked.slot, response=reply.text)

    return on_failure(draft, emit=_failed_draft)


def _prompt(task: CodingTask, failures: str) -> str:
    if not failures:
        return task.spec
    return (
        f"{task.spec}\n\nA PRIOR attempt FAILED the gate. Return a corrected full set of files. "
        f"The gate output was:\n{failures}"
    )


def _failed_draft(given: dict[str, object], error: Exception) -> Candidate:
    asked = convert(given, Draft)
    response = f"[model call failed: {describe_error(error)}]"
    return Candidate(round=asked.round, slot=asked.slot, response=response)


def _validator_body(
    task: CodingTask, timeout: float, environment: Mapping[str, str] | None
) -> Body:
    async def validate(given: dict[str, object]) -> AsyncIterator[Verdict]:
        candidate = convert(given, Candidate)
        drafted = sanitize_candidate_artifacts(parse_artifacts(candidate.response))
        result = await asyncio.to_thread(
            run_gate,
            {**drafted, **task.fixtures},
            task.gate,
            timeout=timeout,
            environment=environment,
        )
        yield Verdict(
            round=candidate.round,
            slot=candidate.slot,
            passed=result.passed,
            returncode=result.returncode,
            summary=result.summary,
        )

    return validate


def _judge_body(n: int, max_rounds: int) -> Body:
    async def judge(given: dict[str, object]) -> AsyncIterator[Solved | Draft | Exhausted]:
        judged = convert(given, JudgedRound)
        for decided in decide_round(judged, n=n, max_rounds=max_rounds, told=_failed_gate):
            yield decided

    return judge


def _failed_gate(verdict: Verdict) -> str:
    return f"[candidate {verdict.slot}] gate exit {verdict.returncode}\n{verdict.summary}"


def ci_responders(task: CodingTask, n: int = 3) -> list[Responder]:
    return [
        DeterministicResponder(seed=i, menu=[task.ci_good if i == n - 1 else task.ci_bad])
        for i in range(n)
    ]


def walkthrough_responders(
    models: list[str] | str, *, temperature: float = 0.6, max_tokens: int = 4096
) -> list[Responder]:
    names = [models] if isinstance(models, str) else list(models)
    return [OllamaResponder(m, temperature=temperature, max_tokens=max_tokens) for m in names]
