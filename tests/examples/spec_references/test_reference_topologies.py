# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reference topologies R-1/R-2/R-3 — CI MODE (product §8).

These run the three reference topologies with DETERMINISTIC stand-in Producers (no network,
reproducible) and assert the wiring each topology exists to exercise. CI mode proves the
WIRING and gates every commit; it deliberately does NOT stand in for the walkthrough (the
spec is explicit that CI mode alone "sanitizes away the thing each topology exists to
demonstrate" — the real adjudication/overlap is the walkthrough, run separately against
local LLMs and documented in docs/walkthroughs/). Here we assert structure: the right events
appear on the record in the right relationships."""

import pytest
from msgspec import Struct  # noqa: F401  (re-exported shapes live in the reference modules)

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.examples.spec_references.ensemble import ensemble_topology
from substrate.examples.spec_references.pipeline import pipeline_topology
from substrate.examples.spec_references.codesynth import codesynth_composed_topology


@pytest.mark.timeout(15)
async def test_r1_ensemble_adjudicates_after_quorum(tmp_path):
    members = {
        f"m{i}": DeterministicResponder(seed=i, menu=["Paris", "Lyon", "Nice"]) for i in range(5)
    }
    adjudicator = DeterministicResponder(seed=99, menu=["m0", "m1", "m2"])
    topo = ensemble_topology(
        "Capital of France?", members=members, adjudicator=adjudicator, quorum=3, deterministic=True
    )
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    kinds = [e["kind"] for e in envs]
    fired = [
        e
        for e in envs
        if e["kind"] == "substrate.TriggerFired"
        and e["payload"].get("trigger_id") == "adjudicate-on-candidate"
    ]
    assert len(fired) == 1
    adj_seq = fired[0]["seq"]
    candidates_before_fire = sum(1 for e in envs if e["kind"] == "Candidate" and e["seq"] < adj_seq)
    assert candidates_before_fire >= 3
    verdict = [e for e in envs if e["kind"] == "Verdict"]
    assert len(verdict) == 1 and verdict[0]["payload"]["chosen"].startswith("m")
    assert kinds[-1] == "substrate.RunFinalised"
    rs = next(e for e in envs if e["kind"] == "substrate.RunStarted")
    assert rs["payload"]["config"]["replay_ceiling"] == "3a"


@pytest.mark.timeout(15)
async def test_r1_cancels_lingering_losers_on_adjudication(tmp_path):
    members = {f"m{i}": DeterministicResponder(seed=i, menu=["Paris"]) for i in range(3)}
    members["slowA"] = DeterministicResponder(seed=101, menu=["Paris"])
    members["slowB"] = DeterministicResponder(seed=102, menu=["Paris"])
    topo = ensemble_topology(
        "Capital of France?",
        members=members,
        adjudicator=DeterministicResponder(seed=1, menu=["m0", "m1", "m2"]),
        quorum=3,
        deterministic=True,
        slow_members=frozenset({"slowA", "slowB"}),
        linger_seconds=5.0,
    )
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))

    cancelled = [e for e in envs if e["kind"] == "substrate.ProducerCancelled"]
    cancelled_kinds = sorted(e["payload"]["producer"]["kind"] for e in cancelled)
    assert cancelled_kinds == ["answer-slowA", "answer-slowB"]
    assert len(cancelled) == 2
    assert not any(e["payload"]["producer"]["kind"] == "adjudicate" for e in cancelled)
    adj_completed = [
        e
        for e in envs
        if e["kind"] == "substrate.ProducerCompleted"
        and e["payload"]["producer"]["kind"] == "adjudicate"
    ]
    assert len(adj_completed) == 1
    verdict = [e for e in envs if e["kind"] == "Verdict"]
    assert len(verdict) == 1 and verdict[0]["payload"]["chosen"].startswith("m")
    tm = [e for e in envs if e["kind"] == "substrate.TerminationMatched"]
    assert any(e["payload"]["decision"] == "cancel-others" for e in tm)
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(20)
async def test_r2_error_cascade_pauses_then_resumes(tmp_path):
    root = tmp_path / "run"
    rows = ["alpha", "beta", "gamma", "delta"]
    topo = pipeline_topology(
        rows,
        transform_model=DeterministicResponder(seed=0),
        fault_row=1,
        hard_fault_row=2,
        malformed_row=3,
        deterministic=True,
    )

    paused = await Runtime(root, persistent=True).run(topo)
    assert paused.status == "paused"
    envs = list(read_record(root))
    kinds = [e["kind"] for e in envs]

    invalid = [e for e in envs if e["kind"] == "substrate.ProducerEmittedInvalidEvent"]
    assert len(invalid) >= 2
    assert all(e["payload"]["reason"] == "unknown_kind" for e in invalid)
    assert "BadEmission" not in kinds

    assert any(e["kind"] == "substrate.InjectionApplied" for e in envs)
    retry_fires = [
        e
        for e in envs
        if e["kind"] == "substrate.TriggerFired"
        and e["payload"].get("trigger_id") == "transform-on-producer-emitted-invalid-event"
    ]
    assert retry_fires, "the retry Trigger must fire on the invalid emission"
    assert any(e["payload"]["resolved_input"].get("prior_reason") for e in retry_fires)
    transformed = [e for e in envs if e["kind"] == "Transformed"]
    assert any(t["payload"]["row"] == 1 and t["payload"]["attempt"] == 2 for t in transformed)

    exhausted = [e for e in envs if e["kind"] == "RetryExhausted"]
    assert len(exhausted) == 1 and exhausted[0]["payload"]["row"] == 2

    ibf = [e for e in envs if e["kind"] == "substrate.InputBuildFailed"]
    assert ibf and any(e["payload"].get("trigger_id") == "transform-on-row" for e in ibf)

    assert "substrate.RunFinalised" not in kinds
    tm = [e for e in envs if e["kind"] == "substrate.TerminationMatched"]
    assert tm and tm[-1]["payload"]["decision"] == "pause-await-input"

    from substrate.examples.spec_references.pipeline import operator_override

    resumed = await Runtime(root, persistent=True).resume(
        topo, resume_event=operator_override(row=2)
    )
    assert resumed.status == "finalised"
    assert resumed.run_id == paused.run_id

    after = list(read_record(root))
    after_kinds = [e["kind"] for e in after]
    assert "OperatorOverride" in after_kinds
    assert any(e["kind"] == "Recovered" and e["payload"]["row"] == 2 for e in after)
    assert "substrate.RunFinalised" in after_kinds
    seqs = [e["seq"] for e in after]
    assert seqs == list(range(len(seqs)))


@pytest.mark.timeout(20)
async def test_r3_composed_exports_only_artifact_ready(tmp_path):
    chunks = [
        "def add(a, b):\n",
        "    return a + b\n",
        "def mul(a, b):\n    return a * b\n",
    ]
    inner_root = tmp_path / "inner"
    topo = codesynth_composed_topology(chunks, str(inner_root), deterministic=True)
    result = await Runtime(tmp_path / "outer").run(topo)
    assert result.status == "finalised"
    outer = list(read_record(tmp_path / "outer"))
    inner = list(read_record(inner_root))
    outer_kinds = [e["kind"] for e in outer]
    assert any(k == "OuterArtifact" for k in outer_kinds)
    assert "CodeChunk" not in outer_kinds and "Declaration" not in outer_kinds
    inner_decls = [e for e in inner if e["kind"] == "Declaration"]
    assert len(inner_decls) == 2
    assert inner[-1]["kind"] == "substrate.RunFinalised"
    rs = next(e for e in outer if e["kind"] == "substrate.RunStarted")
    assert rs["payload"]["topology"]["exports"] == {"ArtifactReady": "OuterArtifact"}
