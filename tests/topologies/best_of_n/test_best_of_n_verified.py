# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Observation contract for best_of_n_verified (sprint 138, application-parity W1.2).

CI: a DeterministicResponder drafter + a deterministic `check` (the substrate-preferred verifier,
no model in the validator slot) drive the loop reproducibly with no network. Asserts the three
outcomes the composed best_of_n loop produces — Solved, Exhausted after correction, and the
independent-judge-model verify branch — on the application's own replayable record.
"""

from __future__ import annotations

import asyncio

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.topologies.applications import best_of_n_verified_topology
from substrate.topologies.applications.best_of_n_verified import _verdict_passed


def _stub_response(responder: object, text: str, prompt: str) -> ModelResponse:
    return ModelResponse(
        text=text,
        usage=ModelUsage(
            model=type(responder).__name__,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,
        ),
    )


class _RaisingResponder:
    def _reply(self, prompt: str) -> str:
        raise RuntimeError("model unreachable")

    async def respond(self, request: ModelRequest) -> ModelResponse:
        text = self._reply(request.prompt)
        return _stub_response(self, text, request.prompt)


class _SpyResponder:
    def __init__(self, reply: str = "an answer") -> None:
        self.prompts: list[str] = []
        self._reply = reply

    def _say(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self._reply

    async def respond(self, request: ModelRequest) -> ModelResponse:
        return _stub_response(self, self._say(request.prompt), request.prompt)


def _run(topo, tmp_path):
    result = asyncio.run(Runtime(tmp_path / "run").run(topo))
    events = list(read_record(tmp_path / "run"))
    return result, events, [e["kind"] for e in events]


def test_the_task_reaches_the_drafter_and_the_candidate_reaches_the_judge(tmp_path) -> None:
    drafter = _SpyResponder(reply="the mitochondria is the powerhouse of the cell")
    judge = _SpyResponder(reply="PASS: correct")
    topo = best_of_n_verified_topology(
        "state one fact about cell biology",
        drafter=drafter,
        verify=judge,
        n=1,
        max_rounds=1,
    )
    _run(topo, tmp_path)
    assert any("cell biology" in p for p in drafter.prompts)
    assert any("cell biology" in p and "powerhouse" in p for p in judge.prompts)


def test_n_below_one_raises_not_silent_no_answer() -> None:
    import pytest

    with pytest.raises(ValueError, match="n must be >= 1"):
        best_of_n_verified_topology(
            "task", drafter=DeterministicResponder(seed=0), verify=lambda r: (True, "ok"), n=0
        )


def test_verdict_parse_is_robust_to_preamble_and_fails_closed() -> None:
    assert _verdict_passed("Sure, my verdict: PASS. It is correct.")[0] is True
    assert _verdict_passed("FAIL — the answer is wrong")[0] is False
    assert _verdict_passed("PASS on correctness, though it could FAIL on style")[0] is True
    assert _verdict_passed("This would FAIL; only later could it PASS")[0] is False
    ok, reason = _verdict_passed("I am not sure about this one")
    assert ok is False and "unparseable" in reason


def test_a_failed_drafter_still_finalises_not_a_stall(tmp_path) -> None:
    topo = best_of_n_verified_topology(
        "any task",
        drafter=_RaisingResponder(),
        verify=lambda response: ("draft failed" not in response, "checked"),
        n=2,
        max_rounds=1,
    )
    result, events, kinds = _run(topo, tmp_path)
    assert result.status == "finalised"
    assert kinds.count("Candidate") == 2
    assert all(
        "draft failed" in e["payload"]["response"] for e in events if e["kind"] == "Candidate"
    )
    assert kinds.count("Verdict") == 2 and "Exhausted" in kinds


def test_a_failed_judge_model_still_produces_a_verdict(tmp_path) -> None:
    topo = best_of_n_verified_topology(
        "explain something",
        drafter=DeterministicResponder(seed=1),
        verify=_RaisingResponder(),
        n=2,
        max_rounds=1,
    )
    result, events, kinds = _run(topo, tmp_path)
    assert result.status == "finalised"
    assert kinds.count("Verdict") == 2
    assert all(not e["payload"]["passed"] for e in events if e["kind"] == "Verdict")
    assert all("verify failed" in e["payload"]["summary"] for e in events if e["kind"] == "Verdict")


def test_a_passing_candidate_is_selected(tmp_path) -> None:
    topo = best_of_n_verified_topology(
        "name a prime number",
        drafter=DeterministicResponder(seed=0),
        verify=lambda response: (True, "accepted"),
        n=3,
        max_rounds=2,
    )
    result, events, kinds = _run(topo, tmp_path)
    assert result.status == "finalised"
    assert kinds.count("Candidate") == 3
    assert kinds.count("Verdict") == 3
    assert all(e["payload"]["passed"] for e in events if e["kind"] == "Verdict")
    assert "Solved" in kinds and "Exhausted" not in kinds
    assert kinds[-1] == "substrate.RunFinalised"
    known = {"Draft", "Candidate", "Verdict", "Solved", "Exhausted", "ModelUsage"}
    assert not any(k not in known and not k.startswith("substrate.") for k in kinds)


def test_all_fail_then_correction_then_exhausted(tmp_path) -> None:
    topo = best_of_n_verified_topology(
        "an impossible task",
        drafter=DeterministicResponder(seed=0),
        verify=lambda response: (False, "rejected"),
        n=2,
        max_rounds=2,
    )
    result, events, kinds = _run(topo, tmp_path)
    assert result.status == "finalised"
    assert kinds.count("Candidate") == 4
    assert {e["payload"]["round"] for e in events if e["kind"] == "Candidate"} == {1, 2}
    assert "Exhausted" in kinds and "Solved" not in kinds
    assert kinds[-1] == "substrate.RunFinalised"


def test_independent_judge_model_verify_branch(tmp_path) -> None:
    topo = best_of_n_verified_topology(
        "explain recursion in one sentence",
        drafter=DeterministicResponder(seed=1),
        verify=DeterministicResponder(seed=2, menu=["PASS: correct and complete"]),
        n=2,
        max_rounds=1,
    )
    result, events, kinds = _run(topo, tmp_path)
    assert result.status == "finalised"
    assert kinds.count("Verdict") == 2
    assert all(e["payload"]["passed"] for e in events if e["kind"] == "Verdict")
    assert "Solved" in kinds
    assert kinds.count("ModelUsage") == 4
