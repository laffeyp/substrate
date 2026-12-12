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

from substrate.termination import any_of, threshold_count
from substrate.kernel.termination import quiescence
from ...kernel.errors import describe_error
from ...failure import on_failure
from ...agents.deterministic_responder import DeterministicResponder
from ...agents.ollama.responder import OllamaResponder
from ...agents.model_call import Responder, ModelRequest
from ...kernel.topology import Initial, Topology

# The shared best-of-N + correction loop composed as a frozen declaration `Fragment`. Its
# records (Candidate, Draft, Exhausted, Solved, Verdict) live with the fragment at
# `substrate.topologies.best_of_n.contracts`, which is where other consumers also read them.
from ..best_of_n import best_of_n_fragment
from ..best_of_n.contracts import Candidate, Draft, Exhausted, Solved, Verdict
from .gate import parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task

__all__ = [
    "Draft",
    "Candidate",
    "Verdict",
    "Solved",
    "Exhausted",
    "coding_flow_topology",
    "ci_responders",
    "walkthrough_responders",
]

_Body = Callable[[Any], AsyncIterator[Any]]


def _drafter_body(task: CodingTask, responders: list[Responder]) -> _Body:
    """The only model work: a Draft -> a Candidate (plus a ModelUsage on a real call). The declaration
    body the Fragment composes; its name derives `drafter`'s `fingerprint.qualname` on the record."""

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
        # drafting is the ONLY model work — meter it: emit the provider's token/latency accounting as
        # a ModelUsage on the record (inert — no Trigger subscribes to it), so the harness can sum
        # per-run tokens/inference instead of reading zeros.
        reply = await responders[slot % len(responders)].respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Candidate(round=rnd, slot=slot, response=reply.text)

    def draft_failed(inp: Any, exc: Exception) -> Candidate:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        return Candidate(
            round=rnd, slot=slot, response=f"[model call failed: {describe_error(exc)}]"
        )

    # A failed model call is a failed CANDIDATE. A drafter that raised left its slot without a Verdict;
    # the round never reached n verdicts and the run ended on the watchdog with no Solved/Exhausted
    # (deepseek-r1 hit its token cap). The same rule run_gate follows — a crashing
    # candidate must not take the run down — applies to drafting: the slot gets a Candidate with no
    # files, the gate grades it "no artifacts", and the round completes.
    # K254 retires this (ledger F127): the swallow becomes propagation, and this wrap goes.
    return on_failure(draft, emit=draft_failed)


def _validator_body(
    task: CodingTask, timeout: float, environment: Mapping[str, str] | None
) -> _Body:
    """A Candidate -> a Verdict, by running the real GATE (deterministic code, no model). The
    declaration body for `validator`."""

    async def validate(inp: Any) -> AsyncIterator[Verdict]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        response = str(inp.get("response", "")) if hasattr(inp, "get") else ""
        # sanitize the candidate (drop injected config/test files) THEN let the trusted fixtures win on
        # collision: a candidate can neither overwrite a test nor inject a conftest/pyproject that
        # neuters the gate (grade-time isolation, review fold).
        artifacts = {**sanitize_candidate_artifacts(parse_artifacts(response)), **task.fixtures}
        # the gate is a blocking subprocess; offload it so N candidates validate CONCURRENTLY (the
        # build-validation parallelism the sequential precursor couldn't do).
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
    """Fires once per round, after all N verdicts are in. The full best-of-N comparison is on the
    record by the time it runs: select the (first) passing candidate -> Solved; else feed every
    candidate's gate failures back into a fresh round -> N Drafts; else, out of rounds -> Exhausted.

    coding_flow keeps its OWN judge body (not best_of_n's default) because its correction feedback
    reads `gate exit {rc}` — coding_flow's validator is a real process gate, so `returncode` is an
    exit code, not a 0/1 proxy — which lands in the round+1 Draft's `context` field on the record.
    Keeping the wording identical to the pre-conversion builder keeps that field byte-equal, so the
    conversion moves only `fingerprint.qualname`."""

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
    """The coding-flow topology as a frozen `Topology` declaration (stage 5): a seeder fans
    out N drafters; each Candidate is gate-validated by a validator; when a round's N verdicts are all
    in, the judge selects the passing candidate (-> Solved), or — if none passed — re-drafts N
    candidates with every failure fed back (round+1), or, out of rounds, emits Exhausted. Terminates on
    Solved or Exhausted. `responders` (one per slot) is the model seam — DeterministicResponder
    stand-ins in CI, OllamaResponder in walkthrough.

    Composes `best_of_n_fragment` — the shared loop (seeder / drafter / validator / judge Producers, the
    `verdicts` View, the three Triggers) — supplying coding_flow's own drafter + validator + judge
    BODIES (the work), and adding only the run-start Initial on the seeder and the loop's termination,
    which a Fragment carries neither of. The seeder is best_of_n's own body; coding_flow pins its own
    judge body so the gate-exit correction feedback is unchanged."""
    job = task or kvstore_task()
    frag = best_of_n_fragment(
        n=n,
        max_rounds=max_rounds,
        draft_body=_drafter_body(job, responders),
        validate_body=_validator_body(job, timeout, environment),
        judge_body=_judge_body(n, max_rounds),
        deterministic=deterministic,
    )
    # the seeder (Producer kind `seeder`, built first by the Fragment) is the run-start Initial; the
    # Fragment carries no initial or termination, so the composing Topology sets both. Solved / Exhausted
    # are the clean terminals; quiescence is the SAFETY net for a run that goes idle anyway.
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
    """CI stand-ins: a deliberate best-of-N mix — the last slot drafts the known-GOOD candidate, the
    rest draft the known-BAD one. So shows real candidates failing the gate and one passing,
    the passing one selected. Deterministic in OUTCOME (which is what the CI test asserts)."""
    return [
        DeterministicResponder(seed=i, menu=[task.ci_good if i == n - 1 else task.ci_bad])
        for i in range(n)
    ]


def walkthrough_responders(
    models: list[str] | str, *, temperature: float = 0.6, max_tokens: int = 4096
) -> list[Responder]:
    """Best-of-N over an ENSEMBLE — one drafter per model. The real diversity in best-of-N comes from
    N DIFFERENT models (each family has its own strengths + failure modes), not just N samples of one;
    so pass several distinct model names — e.g. ["qwen2.5-coder:7b", "deepseek-r1:8b", "llama3:8b"].
    The topology hands slot i to `models[i]`. A single name (or a name repeated) still works — that is
    degenerate best-of-N, sampling-temperature diversity only — but the point is heterogeneity."""
    names = [models] if isinstance(models, str) else list(models)
    # 4096: three small files plus a reasoning model's preamble. 900 truncated deepseek-r1 routinely
    # (); a truncated reply now fails loud and becomes a failed candidate.
    return [OllamaResponder(m, temperature=temperature, max_tokens=max_tokens) for m in names]
