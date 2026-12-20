# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Coding flow as a Topology: N models draft code, a gate tests each, and failures are retried."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping
from typing import Any

from substrate.termination.recipes import any_of, threshold_count
from substrate.termination.policy import quiescence
from substrate.utils import describe_error
from substrate.producer.error_to_event import on_failure
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.ollama.responder import OllamaResponder
from substrate_language_models.model_call import Responder, ModelRequest
from substrate.topology.topology import Initial, Topology

from substrate.topologies.best_of_n import best_of_n_topology
from substrate.topologies.best_of_n.contracts import Candidate, Draft, Exhausted, Solved, Verdict
from .gate import parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task

_Body = Callable[[Any], AsyncIterator[Any]]


def _drafter_body(task: CodingTask, responders: list[Responder]) -> _Body:

    async def draft(inp: Any) -> AsyncIterator[Any]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        context = str(inp.get("context", "")) if hasattr(inp, "get") else ""
        prompt = task.spec
        if context:
            prompt += (
                "\n\nA PRIOR attempt FAILED the gate. Return a corrected full set of files. "
                f"The gate output was:\n{context}"
            )
        reply = await responders[slot % len(responders)].respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Candidate(round=rnd, slot=slot, response=reply.text)

    def draft_failed(inp: Any, exc: Exception) -> Candidate:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        return Candidate(
            round=rnd, slot=slot, response=f"[model call failed: {describe_error(exc)}]"
        )

    return on_failure(draft, emit=draft_failed)


def _validator_body(
    task: CodingTask, timeout: float, environment: Mapping[str, str] | None
) -> _Body:

    async def validate(inp: Any) -> AsyncIterator[Verdict]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        response = str(inp.get("response", "")) if hasattr(inp, "get") else ""
        artifacts = {**sanitize_candidate_artifacts(parse_artifacts(response)), **task.fixtures}
        result = await asyncio.to_thread(
            run_gate, artifacts, task.gate, timeout=timeout, environment=environment
        )
        yield Verdict(
            round=rnd,
            slot=slot,
            passed=result.passed,
            returncode=result.returncode,
            summary=result.summary,
        )

    return validate


def _judge_body(n: int, max_rounds: int) -> _Body:

    async def judge(inp: Any) -> AsyncIterator[Any]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        verdicts = list(inp.get("verdicts", [])) if hasattr(inp, "get") else []
        passing = [v for v in verdicts if v["passed"]]
        if passing:
            yield Solved(round=rnd, slot=int(passing[0]["slot"]))
        elif rnd < max_rounds:
            failures = "\n\n".join(
                f"[candidate {v['slot']}] gate exit {v['returncode']}\n{v['summary']}"
                for v in verdicts
            )
            for i in range(n):
                yield Draft(round=rnd + 1, slot=i, context=failures)
        else:
            yield Exhausted(rounds=rnd)

    return judge


def coding_flow_topology(
    task: CodingTask | None = None,
    *,
    responders: list[Responder],
    n: int = 3,
    max_rounds: int = 2,
    timeout: float = 60.0,
    environment: Mapping[str, str] | None = None,
    deterministic: bool = False,
) -> Topology:
    job = task or kvstore_task()
    rounds = best_of_n_topology(
        n=n,
        max_rounds=max_rounds,
        draft_body=_drafter_body(job, responders),
        validate_body=_validator_body(job, timeout, environment),
        judge_body=_judge_body(n, max_rounds),
        deterministic=deterministic,
    )
    seeder = rounds.producers[0]
    return Topology(
        initial=(Initial(seeder, None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
        includes=(rounds,),
    )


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
