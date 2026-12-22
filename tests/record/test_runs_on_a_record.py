# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests reading a record of several runs: its spans, graph, narration, topology and replay."""

from __future__ import annotations

from pathlib import Path

import pytest
from msgspec import Struct

from substrate.bus.phase import RunStatus
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.producer.input_producer import input_producer
from substrate.record.read_model import Record
from substrate.record.record_reader import read_record
from substrate.record.projections.graph import ProducerStatus, run_graph
from substrate.record.projections.narration import narrate, narration_summary
from substrate.record.replay import replay
from substrate.topology.at_rest import append_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology


class Note(Struct, frozen=True):
    text: str


_NOTE = input_producer(Note)


async def _two_finalised_runs(root: Path) -> None:
    await Runtime(root, persistent=True).run(pause_resume_topology)
    for _ in range(2):
        result = await Runtime(root, persistent=True).resume_with(
            pause_resume_topology,
            Initial(approver, ApprovalGranted(approved=True)),
        )
        assert result.status == "finalised"


async def _finalised_then_at_rest(root: Path) -> None:
    await Runtime(root, persistent=True).run(pause_resume_topology)
    await Runtime(root, persistent=True).resume_with(
        pause_resume_topology,
        Initial(approver, ApprovalGranted(approved=True)),
    )
    append_input(root, Initial(_NOTE, Note(text="between runs")))


@pytest.mark.asyncio
async def test_runs_returns_each_runs_frames_in_order(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _two_finalised_runs(root)
    record = Record.open(root)

    first, second = record.runs()

    envs = list(read_record(root))
    assert first.frames + second.frames == tuple(envs)
    assert first.frames[0]["kind"] == RUN_STARTED and second.frames[0]["kind"] == RUN_STARTED
    assert first.frames[-1]["kind"] == RUN_FINALISED and second.frames[-1]["kind"] == RUN_FINALISED
    assert first.previous_run_id is None
    assert second.previous_run_id == first.run_id
    assert first.run_id != second.run_id
    assert first.finalised and second.finalised
    assert second.first_seq == first.last_seq + 1


def test_runs_of_an_empty_record_is_empty_and_of_a_cut_record_has_a_leading_span() -> None:
    assert Record.of([]).runs() == ()
    cut = Record.of([{"seq": 3, "kind": "Note", "payload": {}}]).runs()
    assert len(cut) == 1 and cut[0].run_id is None and not cut[0].finalised


@pytest.mark.asyncio
async def test_run_graph_on_two_runs_lists_every_instance_and_reports_the_latest_run(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    await _two_finalised_runs(root)

    graph = run_graph(root)

    assert graph.status == RunStatus.FINALISED
    assert [i.kind for i in graph.instances].count("stage2") == 2
    stage2 = [i for i in graph.instances if i.kind == "stage2"]
    assert all(i.status is ProducerStatus.COMPLETED for i in stage2)
    assert len({i.instance for i in graph.instances}) == len(graph.instances)


@pytest.mark.asyncio
async def test_run_graph_reads_the_latest_run_as_paused_when_it_ended_at_rest(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    await _finalised_then_at_rest(root)

    graph = run_graph(root)

    assert graph.status == RunStatus.PAUSED
    assert graph.paused_on == "ApprovalGranted"
    assert graph.final_reason is None


@pytest.mark.asyncio
async def test_narration_summary_on_two_runs_reports_the_latest_run(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _two_finalised_runs(root)
    finalised = narration_summary(root)
    assert finalised.finalised is True
    assert finalised.producers_started == 5

    at_rest = tmp_path / "rest"
    await _finalised_then_at_rest(at_rest)
    summary = narration_summary(at_rest)
    assert summary.finalised is False
    assert summary.final_reason is None
    assert summary.application_events["Note"] == 1


@pytest.mark.asyncio
async def test_narration_names_the_run_a_run_follows(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _two_finalised_runs(root)
    first, second = Record.open(root).runs()

    lines = [line.text for line in narrate(root, lifecycle=True) if line.kind == RUN_STARTED]

    assert lines == [
        f"Run started (run_id={first.run_id}).",
        f"Run started (run_id={second.run_id}, after run {first.run_id}).",
    ]


@pytest.mark.asyncio
async def test_topology_of_a_two_run_record_is_the_latest_runs(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _two_finalised_runs(root)
    record = Record.open(root)
    first, second = record.runs()
    assert record.topology() == Record.of(list(second.frames)).topology()
    assert record.topology() == Record.of(list(first.frames)).topology()


@pytest.mark.asyncio
async def test_replay_reads_completeness_and_ceiling_from_the_latest_run(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _two_finalised_runs(root)
    both = replay(root, level="3a")
    assert both.complete is True
    assert both.counts[RUN_STARTED] == 2 and both.counts[RUN_FINALISED] == 2
    assert both.mismatches == ()

    at_rest = tmp_path / "rest"
    await _finalised_then_at_rest(at_rest)
    assert replay(at_rest, level="2").complete is False
    assert replay(at_rest, level="2").mismatches == ()


def _two_runs(first_ceiling: str, second_ceiling: str) -> list[dict[str, object]]:
    def opened(seq: int, ceiling: str) -> dict[str, object]:
        manifest = {
            "config": {"replay_ceiling": ceiling},
            "topology": {"producer_kinds": [{"kind": "k", "deterministic": True}]},
        }
        return {"seq": seq, "kind": RUN_STARTED, "payload": manifest}

    return [
        opened(0, first_ceiling),
        {"seq": 1, "kind": RUN_FINALISED, "payload": {}},
        opened(2, second_ceiling),
        {"seq": 3, "kind": RUN_FINALISED, "payload": {}},
    ]


def test_the_replay_ceiling_is_the_latest_runs() -> None:
    assert replay(_two_runs("3b", "3a"), level="3a").preconditions_ok is True
    refused = replay(_two_runs("3a", "3b"), level="3a")
    assert refused.preconditions_ok is False
    assert refused.refusal_reason is not None and "'3b'" in refused.refusal_reason
