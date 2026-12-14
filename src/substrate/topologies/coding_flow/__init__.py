# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""coding_flow — best-of-N code generation with build-validation and a correction loop.

The precursor (prompt-factory) orchestrated open-source models to write code ONE candidate at a
time, validated by a project build. This topology generalizes that and adds the thing Substrate
makes free that a sequential orchestrator can't: N candidates drafted CONCURRENTLY — typically one
from each of N DIFFERENT models (an ensemble: qwen-coder, deepseek, llama, … each with its own
strengths and failure modes — that heterogeneity, not just sampling temperature, is where best-of-N
gets its diversity) — each build-validated in parallel, the passing one selected; and on a round
where none pass, the gate failures are fed back into a fresh round of N drafters, bounded. The whole
search — every candidate, every gate run, every correction round — is one replayable record.

Heterogeneous by the rule: DRAFTING (initial + correction) is the only model work. SEEDING,
VALIDATION (running the gate), SELECTING, and CORRECTING are deterministic code — the truth is a
test run, never an LLM's opinion of its own code.

    seeder ─N×Draft─▶ drafter (MODEL) ─Candidate─▶ validator (runs the GATE) ─Verdict─┐
                         ▲                                                            │
       Draft(round+1, failures) ◀── judge ◀──[round done, none passed, rounds left]──┤
                          Exhausted ◀── judge ◀──[round done, none passed, out of rounds]
                             Solved ◀── judge ◀──[round done, one passed]─────────────┘

The judge fires ONCE per round, after all N verdicts land — so the full best-of-N comparison is on
the record before it selects, corrects, or gives up.

The flow is NOT replay-deterministic (the gate is a real subprocess — variable timing, so verdict
order varies); it is OUTCOME-deterministic in CI (a known-good candidate passes -> Solved). So it is
a RUN-and-observe demo, not a committed-record replay demo — `deterministic=False` is honest.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping
from typing import Any

from substrate.termination.recipes import any_of, threshold_count
from substrate.termination.policy import quiescence
from ..._support.errors import describe_error
from ...producer.failure import on_failure
from ...models.deterministic_responder import DeterministicResponder
from ...models.ollama.responder import OllamaResponder
from ...models.model_call import Responder, ModelRequest
from ...topology.definition import Initial, Topology

from ..best_of_n import best_of_n_fragment
from ..best_of_n.contracts import Candidate, Draft, Exhausted, Solved, Verdict
from .gate import parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task

__all__ = [
    "coding_flow_topology",
    "ci_responders",
    "walkthrough_responders",
]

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
    frag = best_of_n_fragment(
        n=n,
        max_rounds=max_rounds,
        draft_body=_drafter_body(job, responders),
        validate_body=_validator_body(job, timeout, environment),
        judge_body=_judge_body(n, max_rounds),
        deterministic=deterministic,
    )
    seeder = frag.producers[0]
    return Topology(
        producers=frag.producers,
        views=frag.views,
        triggers=frag.triggers,
        initial=(Initial(seeder, None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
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
