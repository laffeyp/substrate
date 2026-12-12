# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K340 (editor shared item 0(d)): an application event appended to a session's record during a
turn or between turns.

`append_at_rest` appends to a PAUSED record without resuming it: the event, then the pause
restated, so the record still ends paused (kernel vocabulary v0.4, AT-REST APPEND).
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
from substrate.kernel.kinds import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION
from substrate.kernel.errors import BusLockedError
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.producer import Producer
from substrate.kernel.external_event import RecordNotAtRestError, append_at_rest
from substrate.kernel.runtime import Runtime
from substrate.kernel.termination import Decision
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.registration import RegistrationError
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology


class Note(Struct, frozen=True):
    text: str


async def _paused(root: Path) -> list[dict[str, Any]]:
    result = await Runtime(root, persistent=True).run(pause_resume_topology)
    assert result.status == "paused"
    return list(read_record(root))


# ── the kernel call ──────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_append_at_rest_appends_the_event_and_restates_the_pause(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    before = await _paused(root)
    pause = before[-1]
    assert pause["kind"] == TERMINATION_MATCHED

    seq = append_at_rest(root, Note(text="saved a.py"))

    after = list(read_record(root))
    assert after[: len(before)] == before, "nothing already on the record moves"
    assert seq == pause["seq"] + 1
    added = after[len(before) :]
    assert [e["kind"] for e in added] == ["Note", TERMINATION_MATCHED]
    assert added[0]["seq"] == seq and added[0]["producer"] is None
    assert added[0]["payload"] == {"text": "saved a.py"}
    assert added[1]["seq"] == seq + 1
    assert added[1]["payload"] == pause["payload"], "the pause is restated as it was"


@pytest.mark.asyncio
async def test_a_record_appended_at_rest_still_resumes(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _paused(root)
    append_at_rest(root, Note(text="one"))
    append_at_rest(root, Note(text="two"))

    result = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert result.status == "finalised"
    envs = list(read_record(root))
    assert [e["seq"] for e in envs] == list(range(len(envs))), "one dense sequence"
    kinds = [e["kind"] for e in envs]
    assert kinds.count("Note") == 2
    assert kinds.index("Stage2Done") > kinds.index("ApprovalGranted") > kinds.index("Note")


@pytest.mark.asyncio
async def test_an_oversized_event_goes_to_the_blob_store(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    await _paused(root)
    big = "x" * (BLOB_THRESHOLD_BYTES + 1)
    append_at_rest(root, Note(text=big))
    raw = [e for e in read_record(root) if e["kind"] == "Note"][0]
    assert "$blob" in raw["payload"]
    resolved = [e for e in read_record(root, resolve_blobs=True) if e["kind"] == "Note"][0]
    assert resolved["payload"] == {"text": big}


@pytest.mark.asyncio
async def test_refusals_leave_the_record_unchanged(tmp_path: Path) -> None:
    with pytest.raises(RecordNotAtRestError):
        append_at_rest(tmp_path / "none", Note(text="x"))

    class _Reserved(Struct, frozen=True):
        x: int

    _Reserved.__name__ = "substrate.Forged"
    root = tmp_path / "rec"
    await _paused(root)
    before = list(read_record(root))
    with pytest.raises(RegistrationError):
        append_at_rest(root, _Reserved(x=1))
    assert list(read_record(root)) == before


@pytest.mark.asyncio
async def test_an_append_to_a_finalised_record_starts_the_next_run_and_ends_at_rest(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    stage1 = Producer(_stage1, (api_stage1_done(),))
    result = await Runtime(root, persistent=True).run(
        Topology(producers=(stage1,), initial=(Initial(stage1, input=None),))
    )
    assert result.status == "finalised"
    before = list(read_record(root))

    seq = append_at_rest(root, Note(text="after the end"))

    after = list(read_record(root))
    assert after[: len(before)] == before
    added = after[len(before) :]
    assert [e["kind"] for e in added] == [RUN_STARTED, "Note", TERMINATION_MATCHED]
    assert [e["seq"] for e in after] == list(range(len(after)))
    assert added[1]["seq"] == seq
    started = added[0]["payload"]
    assert started["run_id"] != result.run_id
    assert started["previous_run_id"] == result.run_id
    assert started["topology"] == before[0]["payload"]["topology"]
    assert started["config"]["vocab_version"] == VOCAB_VERSION
    assert added[2]["payload"] == {
        "policy": before[0]["payload"]["topology"]["policies"][0],
        "decision": Decision.PAUSE_AWAIT_INPUT.value,
    }
    assert "previous_run_id" not in before[0]["payload"]


@pytest.mark.asyncio
async def test_a_record_appended_at_rest_after_its_end_resumes_the_run_it_started(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    await Runtime(root, persistent=True).run(pause_resume_topology)
    await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    append_at_rest(root, Note(text="between runs"))
    at_rest = list(read_record(root))
    second_run = [e for e in at_rest if e["kind"] == RUN_STARTED][1]["payload"]["run_id"]
    assert at_rest[-1]["kind"] == TERMINATION_MATCHED
    assert at_rest[-1]["payload"]["resume_condition"] == "ApprovalGranted"

    result = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )

    assert result.status == "finalised"
    assert result.run_id == second_run
    envs = list(read_record(root))
    assert [e["kind"] for e in envs].count(RUN_STARTED) == 2
    assert envs[-1]["kind"] == RUN_FINALISED


def api_stage1_done() -> type:
    from tests.support.pause_resume import Stage1Done

    return Stage1Done


async def _stage1(_input: Any) -> Any:
    from tests.support.pause_resume import Stage1Done

    yield Stage1Done(value=1)


@pytest.mark.asyncio
async def test_a_live_run_holds_the_lock(tmp_path: Path) -> None:
    root = tmp_path / "rec"
    entered = asyncio.Event()
    release = asyncio.Event()

    async def _waits(_input: Any) -> Any:
        from tests.support.pause_resume import Stage1Done

        entered.set()
        await release.wait()
        yield Stage1Done(value=1)

    from tests.support.pause_resume import Stage1Done

    waits = Producer(_waits, (Stage1Done,))
    topology = Topology(producers=(waits,), initial=(Initial(waits, input=None),))

    task = asyncio.create_task(Runtime(root, persistent=True).run(topology))
    await asyncio.wait_for(entered.wait(), timeout=10)
    with pytest.raises(BusLockedError):
        append_at_rest(root, Note(text="x"))
    release.set()
    assert (await task).status == "finalised"
    assert "Note" not in [e["kind"] for e in read_record(root)]
