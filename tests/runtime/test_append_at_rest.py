# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests `append_input`: an event appended to a record at rest, and what it refuses."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
)
from substrate.exceptions import BusLockedError, RegistrationError
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.record.exceptions import RecordNotAtRestError
from substrate.record.record_reader import read_record
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
from substrate.termination.policy import Decision
from substrate.termination.recipes import any_of, pause_await_input
from substrate.termination.policy import quiescence
from substrate.topology.at_rest import append_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from tests.support.pause_resume import (
    ApprovalGranted,
    Stage1Done,
    approver,
    pause_resume_topology,
    paused_when,
)


class Note(Struct, frozen=True):
    text: str


_NOTE_INPUTS = input_producer(Note)


def _pausing() -> Topology:
    return Topology(
        producers=(_NOTE_INPUTS,),
        initial=pause_resume_topology.initial,
        termination=pause_resume_topology.termination,
        includes=(pause_resume_topology,),
    )


def _resumable_with_notes() -> Topology:
    return Topology(
        producers=(_NOTE_INPUTS,),
        initial=pause_resume_topology.initial,
        termination=any_of(
            pause_await_input(paused_when, resume_condition="ApprovalGranted"),
            quiescence(),
        ),
        includes=(pause_resume_topology,),
    )


async def _paused(root: Path) -> list[dict[str, Any]]:
    result = await Runtime(root, persistent=True).run(_pausing())
    assert result.status == "paused"
    return list(read_record(root))


@pytest.mark.asyncio
async def test_append_at_rest_appends_the_event_and_restates_the_pause(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    before = await _paused(root)
    pause = before[-1]
    assert pause["kind"] == TERMINATION_MATCHED

    seq = append_input(root, Initial(_NOTE_INPUTS, Note(text="saved a.py")))

    after = list(read_record(root))
    assert after[: len(before)] == before
    added = after[len(before) :]
    assert [e["kind"] for e in added] == [
        TRIGGER_FIRED,
        PRODUCER_STARTED,
        "Note",
        PRODUCER_COMPLETED,
        TERMINATION_MATCHED,
    ]
    assert after[seq]["payload"] == {"text": "saved a.py"}
    assert added[-1]["payload"] == pause["payload"]


@pytest.mark.asyncio
async def test_a_record_appended_at_rest_still_resumes(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _paused(root)
    append_input(root, Initial(_NOTE_INPUTS, Note(text="one")))
    append_input(root, Initial(_NOTE_INPUTS, Note(text="two")))

    result = await Runtime(root, persistent=True).resume_with(
        _resumable_with_notes(),
        Initial(approver, ApprovalGranted(approved=True)),
    )
    assert result.status == "finalised"
    envs = list(read_record(root))
    assert [e["seq"] for e in envs] == list(range(len(envs)))
    kinds = [e["kind"] for e in envs]
    assert kinds.count("Note") == 2
    assert kinds.index("Stage2Done") > kinds.index("ApprovalGranted") > kinds.index("Note")


@pytest.mark.asyncio
async def test_an_oversized_event_goes_to_the_blob_store(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _paused(root)
    big = "x" * (BLOB_THRESHOLD_BYTES + 1)
    seq = append_input(root, Initial(_NOTE_INPUTS, Note(text=big)))
    raw = [e for e in read_record(root) if e["kind"] == "Note"][0]
    assert "$blob" in raw["payload"]
    resolved = [e for e in read_record(root, resolve_blobs=True) if e["kind"] == "Note"][0]
    assert resolved["payload"] == {"text": big}
    assert raw["seq"] == seq


@pytest.mark.asyncio
async def test_refusals_leave_the_record_unchanged(tmp_path: Path) -> None:
    with pytest.raises(RecordNotAtRestError):
        append_input(tmp_path / "none", Initial(_NOTE_INPUTS, Note(text="x")))

    class _Reserved(Struct, frozen=True):
        x: int

    _Reserved.__name__ = "substrate.Forged"
    root = tmp_path / "rec"
    await _paused(root)
    before = list(read_record(root))
    with pytest.raises(RegistrationError):
        append_input(root, Initial(_NOTE_INPUTS, _Reserved(x=1)))
    assert list(read_record(root)) == before


@pytest.mark.asyncio
async def test_an_append_to_a_finalised_record_starts_the_next_run_and_ends_at_rest(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    stage1 = Producer(_stage1, (Stage1Done,))
    result = await Runtime(root, persistent=True).run(
        Topology(producers=(stage1,), initial=(Initial(stage1, input=None),))
    )
    assert result.status == "finalised"
    before = list(read_record(root))

    seq = append_input(root, Initial(_NOTE_INPUTS, Note(text="after the end")))

    after = list(read_record(root))
    assert after[: len(before)] == before
    added = after[len(before) :]
    assert [e["kind"] for e in added][:3] == [RUN_STARTED, TRIGGER_FIRED, PRODUCER_STARTED]
    assert "Note" in [e["kind"] for e in added]
    assert added[-1]["kind"] == TERMINATION_MATCHED
    assert after[seq]["kind"] == "Note"
    assert [e["seq"] for e in after] == list(range(len(after)))
    assert added[-1]["payload"] == {
        "policy": before[0]["payload"]["topology"]["policies"][0],
        "decision": Decision.PAUSE_AWAIT_INPUT.value,
    }
    assert "previous_run_id" not in before[0]["payload"]
    started = added[0]["payload"]
    assert started["run_id"] != result.run_id
    assert started["previous_run_id"] == result.run_id
    assert started["topology"] == before[0]["payload"]["topology"]
    assert started["config"]["vocab_version"] == VOCAB_VERSION


@pytest.mark.asyncio
async def test_a_record_appended_at_rest_after_its_end_resumes_the_run_it_started(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    topo = _resumable_with_notes()
    await Runtime(root, persistent=True).run(topo)
    await Runtime(root, persistent=True).resume_with(
        topo, Initial(approver, ApprovalGranted(approved=True))
    )
    append_input(root, Initial(_NOTE_INPUTS, Note(text="between runs")))
    at_rest = list(read_record(root))
    second_run = [e for e in at_rest if e["kind"] == RUN_STARTED][1]["payload"]["run_id"]
    assert at_rest[-1]["kind"] == TERMINATION_MATCHED
    assert at_rest[-1]["payload"]["resume_condition"] == "ApprovalGranted"

    result = await Runtime(root, persistent=True).resume_with(
        topo, Initial(approver, ApprovalGranted(approved=True))
    )

    assert result.status == "finalised"
    assert result.run_id == second_run
    envs = list(read_record(root))
    assert [e["kind"] for e in envs].count(RUN_STARTED) == 2
    assert envs[-1]["kind"] == RUN_FINALISED


async def _stage1(_input: object) -> AsyncIterator[Stage1Done]:
    yield Stage1Done(value=1)


@pytest.mark.asyncio
async def test_a_live_run_holds_the_lock(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    entered = asyncio.Event()
    release = asyncio.Event()

    async def _waits(_input: object) -> AsyncIterator[Stage1Done]:
        entered.set()
        await release.wait()
        yield Stage1Done(value=1)

    waits = Producer(_waits, (Stage1Done,))
    topology = Topology(producers=(waits,), initial=(Initial(waits, input=None),))

    task = asyncio.create_task(Runtime(root, persistent=True).run(topology))
    await asyncio.wait_for(entered.wait(), timeout=10)
    with pytest.raises(BusLockedError):
        append_input(root, Initial(_NOTE_INPUTS, Note(text="x")))
    release.set()
    assert (await task).status == "finalised"
    assert "Note" not in [e["kind"] for e in read_record(root)]
