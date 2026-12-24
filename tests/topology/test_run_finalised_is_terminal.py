# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each `RunFinalised` closes its run, and the next frame starts a new run."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate.event.kinds import RUN_FINALISED, RUN_STARTED, TRIGGER_FIRED, PRODUCER_STARTED
from substrate.producer.input_producer import input_producer
from substrate.record.record_reader import read_record
from substrate.producer.producer import Producer
from substrate.topology.at_rest import append_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import PerEvent, Trigger
from substrate.termination.recipes import threshold_count
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology


class Note(Struct, frozen=True):
    text: str


_NOTE_INPUTS = input_producer(Note)


def _resumable_pause() -> Topology:
    return pause_resume_topology


async def _finalised(root: Path) -> list[dict[str, Any]]:
    paused = await Runtime(root, persistent=True).run(_resumable_pause())
    assert paused.status == "paused"
    finished = await Runtime(root, persistent=True).resume_with(
        _resumable_pause(), Initial(approver, ApprovalGranted(approved=True))
    )
    assert finished.status == "finalised"
    envs = list(read_record(root))
    assert envs[-1]["kind"] == RUN_FINALISED
    return envs


async def _delivered_twice(root: Path) -> list[dict[str, Any]]:
    await _finalised(root)
    again = await Runtime(root, persistent=True).resume_with(
        _resumable_pause(), Initial(approver, ApprovalGranted(approved=True))
    )
    assert again.status == "finalised"
    return list(read_record(root))


def _run_ids_closed(envs: list[dict[str, Any]]) -> list[str | None]:
    closed: list[str | None] = []
    current: str | None = None
    for env in envs:
        if env["kind"] == RUN_STARTED:
            current = env["payload"]["run_id"]
        elif env["kind"] == RUN_FINALISED:
            closed.append(current)
    return closed


@pytest.mark.asyncio
async def test_each_run_finalised_closes_a_distinct_run_id(tmp_path: Path) -> None:
    envs = await _delivered_twice(tmp_path / "rec")
    closed = _run_ids_closed(envs)
    assert len(closed) == 2
    assert None not in closed
    assert len(set(closed)) == len(closed)


@pytest.mark.asyncio
async def test_no_frame_of_a_run_follows_its_run_finalised(tmp_path: Path) -> None:
    envs = await _delivered_twice(tmp_path / "rec")
    for index, env in enumerate(envs[:-1]):
        if env["kind"] == RUN_FINALISED:
            assert envs[index + 1]["kind"] == RUN_STARTED, (
                f"frame {envs[index + 1]['seq']} ({envs[index + 1]['kind']}) follows the "
                f"RunFinalised at seq {env['seq']} without a new RunStarted"
            )


@pytest.mark.asyncio
async def test_an_append_to_a_finalised_record_writes_a_new_run_started_first(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    before = await _finalised(root)
    first_run = before[0]["payload"]["run_id"]

    seq = append_input(root, Initial(_NOTE_INPUTS, Note(text="after-end")))
    after = list(read_record(root))
    added = after[len(before) :]
    assert [e["kind"] for e in added][:4] == [
        RUN_STARTED,
        TRIGGER_FIRED,
        PRODUCER_STARTED,
        "Note",
    ]
    assert after[seq]["kind"] == "Note"
    assert added[0]["payload"]["run_id"] != first_run


class Asked(Struct, frozen=True):
    text: str


class Answered(Struct, frozen=True):
    text: str


_ASKED_INPUTS = input_producer(Asked)


async def _answer(given: dict[str, str]) -> AsyncIterator[Answered]:
    yield Answered(text=given["text"])


_answerer = Producer(_answer, (Answered,))


def _threshold_topology() -> Topology:
    return Topology(
        producers=(_answerer, _ASKED_INPUTS),
        initial=(Initial(_answerer, input={"text": "first"}),),
        triggers=(
            Trigger(
                on=Asked,
                start=_answerer,
                input=lambda context: {"text": context.event.text},
                policy=PerEvent(),
            ),
        ),
        termination=threshold_count("Answered", 1),
    )


@pytest.mark.asyncio
async def test_a_threshold_count_run_started_after_a_run_finalised_counts_from_zero(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    first = await Runtime(root, persistent=True).run(_threshold_topology())
    assert first.status == "finalised"

    second = await Runtime(root, persistent=True).resume_with(
        _threshold_topology(),
        Initial(_ASKED_INPUTS, Asked(text="second")),
    )

    assert second.status == "finalised"
    assert second.run_id != first.run_id
    kinds = [e["kind"] for e in read_record(root)]
    second_run = kinds[kinds.index(RUN_FINALISED) + 1 :]
    assert second_run[:4] == [RUN_STARTED, TRIGGER_FIRED, PRODUCER_STARTED, "Asked"]
    assert second_run.index("Answered") < second_run.index(RUN_FINALISED), (
        "the new run finalised before its own threshold of one Answered"
    )
    assert second_run.count("Answered") == 1
    assert second_run[-1] == RUN_FINALISED
