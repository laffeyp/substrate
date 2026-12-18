# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a paused persistent run resumes in a new Runtime from its record alone."""

from pathlib import Path

import pytest
from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.exceptions import RegistrationError
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.termination.recipes import (
    all_completed,
    any_of,
    pause_await_input,
    threshold_count,
)
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.testing_support.assertions import normalize
from substrate.testing_support.assertions import pin_frames
from tests.support.pause_resume import (
    ApprovalGranted,
    on_approval_trigger,
    pause_resume_topology,
    paused_when,
    stage1_producer,
    stage2_producer,
)

_FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "characterization"


def make_approval():
    return ApprovalGranted(approved=True)


async def test_pause_then_resume_in_fresh_runtime_continues_with_continuous_seq(tmp_path):
    root = tmp_path / "run"

    paused = await Runtime(root, persistent=True).run(pause_resume_topology)
    assert paused.status == "paused"

    envs_at_pause = list(read_record(root))
    kinds_at_pause = [e["kind"] for e in envs_at_pause]
    assert "Stage1Done" in kinds_at_pause
    assert "substrate.TerminationMatched" in kinds_at_pause
    assert "substrate.RunFinalised" not in kinds_at_pause
    assert "Stage2Done" not in kinds_at_pause
    seqs_at_pause = [e["seq"] for e in envs_at_pause]
    assert seqs_at_pause == list(range(len(seqs_at_pause)))
    last_seq_at_pause = seqs_at_pause[-1]
    run_id_at_pause = envs_at_pause[0]["payload"]["run_id"]

    resumed = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert resumed.status == "finalised"
    assert resumed.run_id == run_id_at_pause

    envs_after = list(read_record(root))
    kinds_after = [e["kind"] for e in envs_after]
    assert "ApprovalGranted" in kinds_after
    assert "Stage2Done" in kinds_after
    assert "substrate.RunFinalised" in kinds_after

    seqs_after = [e["seq"] for e in envs_after]
    assert seqs_after == list(range(len(seqs_after)))
    new_envs = envs_after[len(envs_at_pause) :]
    assert [e["seq"] for e in new_envs] == list(
        range(last_seq_at_pause + 1, last_seq_at_pause + 1 + len(new_envs))
    )
    approval = next(e for e in new_envs if e["kind"] == "ApprovalGranted")
    assert approval["producer"] is None

    stage2 = next(e for e in envs_after if e["kind"] == "Stage2Done")
    assert stage2["payload"]["value"] == 2


async def _run_pause_resume(root) -> None:
    await Runtime(root, persistent=True).run(pause_resume_topology)
    await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )


async def test_resume_frame_stream_is_pinned(tmp_path):
    root = tmp_path / "run"
    await _run_pause_resume(root)
    diffs = pin_frames(normalize(list(read_record(root))), _FIXTURE_DIR / "resume.frames.json")
    assert diffs == [], f"resume frame stream diverged from the committed fixture: {diffs[:5]}"


def _pause_when_quiescent(context):
    return Decision.PAUSE_AWAIT_INPUT if context.quiescent else Decision.CONTINUE


async def test_a_pause_with_no_resume_condition_records_it_as_null(tmp_path):
    topology = Topology(
        producers=(stage1_producer,),
        initial=(Initial(stage1_producer, input=None),),
        termination=TerminationPolicy("pause-when-quiescent", _pause_when_quiescent),
    )

    result = await Runtime(tmp_path / "run", persistent=True).run(topology)

    assert result.status == "paused"
    assert list(read_record(tmp_path / "run"))[-1]["payload"] == {
        "policy": "pause-when-quiescent",
        "decision": "pause-await-input",
        "resume_condition": None,
    }


class _Versioned(Struct, frozen=True):
    x: int


async def _v_producer(_input):
    yield _Versioned(x=1)


def _versioned_topology(ver):
    p = Producer(_v_producer, (_Versioned,), schema_version=ver)
    return Topology(
        producers=(p,),
        initial=(Initial(p, input=None),),
        termination=threshold_count("substrate.ProducerCompleted", 1),
    )


async def test_f_schema_2_each_run_interprets_via_its_own_manifest(tmp_path):
    persistent_bus = tmp_path / "bus"
    run_v1 = persistent_bus / "run-v1"
    run_v2 = persistent_bus / "run-v2"

    r1 = await Runtime(run_v1, persistent=True).run(_versioned_topology(1))
    r2 = await Runtime(run_v2, persistent=True).run(_versioned_topology(2))
    assert r1.status == "finalised" and r2.status == "finalised"

    def _manifest_version(root):
        rs = next(e for e in read_record(root) if e["kind"] == "substrate.RunStarted")
        return rs["payload"]["topology"]["producer_kinds"][0]["schema_version"]

    def _event_schema(root):
        return next(e for e in read_record(root) if e["kind"] == "_Versioned")["schema"]

    assert _manifest_version(run_v1) == 1
    assert _manifest_version(run_v2) == 2
    assert _event_schema(run_v1) == "_Versioned@1"
    assert _event_schema(run_v2) == "_Versioned@2"
    assert _manifest_version(run_v1) == 1


async def test_resume_requires_persistent_mode(tmp_path):
    rt = Runtime(tmp_path / "run", persistent=False)
    with pytest.raises(RegistrationError, match="resume requires persistent"):
        await rt.resume(pause_resume_topology, resume_event=ApprovalGranted(approved=True))


async def test_resume_rejects_reserved_kind_event(tmp_path):
    root = tmp_path / "run"
    await Runtime(root, persistent=True).run(pause_resume_topology)

    class RunStarted(Struct, frozen=True):
        pass

    reserved = type("Reserved", (Struct,), {})
    reserved.__name__ = "substrate.Injected"
    with pytest.raises(RegistrationError, match="reserved"):
        await Runtime(root, persistent=True).resume(pause_resume_topology, resume_event=reserved())


_all_completed_pause_topology = Topology(
    producers=(stage1_producer, stage2_producer),
    initial=(Initial(stage1_producer, input=None),),
    triggers=(on_approval_trigger(),),
    termination=any_of(
        pause_await_input(paused_when, resume_condition="ApprovalGranted"),
        all_completed(),
    ),
    external=(ApprovalGranted,),
)


@pytest.mark.timeout(10)
async def test_resume_on_all_completed_fails_loud_instead_of_hanging(tmp_path):
    root = tmp_path / "run"
    paused = await Runtime(root, persistent=True).run(_all_completed_pause_topology)
    assert paused.status == "paused"

    resumed = await Runtime(root, persistent=True).resume(
        _all_completed_pause_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert resumed.status == "failed"
    finals = [e for e in read_record(root) if e["kind"] == "substrate.RunFinalised"]
    assert finals, "the stuck run must record a RunFinalised, not hang silently"
    assert finals[-1]["payload"]["reason"] == "stuck_quiescent"
    assert "all_completed" in finals[-1]["payload"]["policy"]
