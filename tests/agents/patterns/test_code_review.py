# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code review topology — CI MODE structural tests (Sprint 130).

Deterministic stand-in reviewers (no network), asserting the wiring the topology exists to
exercise: role-distinct reviewers run concurrently, a Bus-view predicate fires the judge once
at quorum, the verdict is grounded in the critiques on the bus, and cancel-all-others cancels
the reviewers still running when the judge completes. CI mode proves the WIRING; the real
role-distinct critique quality is the walkthrough (run separately against local LLMs).
"""

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.patterns.code_review import DEFAULT_ROLES, code_review_topology

CODE = "def f(x):\n    return x/0\n"


def _responders() -> dict[str, DeterministicResponder]:
    return {role: DeterministicResponder(seed=i) for i, role in enumerate(DEFAULT_ROLES)}


@pytest.mark.timeout(15)
async def test_judge_fires_once_at_quorum(tmp_path):
    topo = code_review_topology(
        CODE,
        responders=_responders(),
        judge=DeterministicResponder(seed=99),
        quorum=3,
        deterministic=True,
    )
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))

    fired = [
        e
        for e in envs
        if e["kind"] == "substrate.TriggerFired" and e["payload"].get("trigger_id") == "adjudicate"
    ]
    assert len(fired) == 1
    adj_seq = fired[0]["seq"]
    critiques_before = sum(1 for e in envs if e["kind"] == "CritiquePosted" and e["seq"] < adj_seq)
    assert critiques_before >= 3
    verdict = [e for e in envs if e["kind"] == "VerdictRendered"]
    assert len(verdict) == 1
    assert envs[-1]["kind"] == "substrate.RunFinalised"
    rs = next(e for e in envs if e["kind"] == "substrate.RunStarted")
    assert rs["payload"]["config"]["replay_ceiling"] == "3a"


@pytest.mark.timeout(15)
async def test_verdict_grounded_in_critiques(tmp_path):
    topo = code_review_topology(
        CODE, responders=_responders(), judge=DeterministicResponder(seed=7), quorum=3
    )
    await Runtime(tmp_path / "run").run(topo)
    envs = list(read_record(tmp_path / "run"))
    verdict = next(e for e in envs if e["kind"] == "VerdictRendered")
    assert verdict["payload"]["n_critiques"] >= 3
    assert len(verdict["payload"]["cited_roles"]) >= 1
    assert set(verdict["payload"]["cited_roles"]) <= set(DEFAULT_ROLES)
    assert verdict["payload"]["decision"] in {"approve", "request-changes", "block"}


@pytest.mark.timeout(15)
async def test_cancel_others_records_cancellation(tmp_path):
    topo = code_review_topology(
        CODE,
        responders=_responders(),
        judge=DeterministicResponder(seed=1),
        quorum=3,
        deterministic=True,
        slow_roles=frozenset({"correctness", "clarity"}),
        linger_seconds=5.0,
    )
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))

    cancelled = sorted(
        e["payload"]["producer"]["kind"] for e in envs if e["kind"] == "substrate.ProducerCancelled"
    )
    assert cancelled == ["reviewer-clarity", "reviewer-correctness"]
    assert not any(
        e["kind"] == "substrate.ProducerCancelled" and e["payload"]["producer"]["kind"] == "judge"
        for e in envs
    )
    tm = [e for e in envs if e["kind"] == "substrate.TerminationMatched"]
    assert any(e["payload"]["decision"] == "cancel-others" for e in tm)
    assert envs[-1]["kind"] == "substrate.RunFinalised"


class _VerdictJudge(DeterministicResponder):
    def __init__(self, reply: str) -> None:
        super().__init__(seed=0)
        self._reply = reply

    def _canned(self, prompt: str) -> str:
        return self._reply

    async def arespond(self, prompt: str) -> str:
        return self._reply


@pytest.mark.timeout(15)
@pytest.mark.parametrize(
    ("reply", "decision"),
    [
        ("The injection is the most serious. Verdict: block", "block"),
        ("Nothing here would block a merge; approve", "approve"),
        ("Style nits only, but not approve as is: request-changes", "request-changes"),
    ],
)
async def test_judge_decision_comes_from_the_model_reply(tmp_path, reply, decision):
    topo = code_review_topology(
        CODE, responders=_responders(), judge=_VerdictJudge(reply), quorum=3
    )
    await Runtime(tmp_path / "run").run(topo)
    verdict = next(e for e in read_record(tmp_path / "run") if e["kind"] == "VerdictRendered")
    assert verdict["payload"]["decision"] == decision
