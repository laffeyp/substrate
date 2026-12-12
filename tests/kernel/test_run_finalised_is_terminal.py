# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate.kernel.kinds import RUN_FINALISED, RUN_STARTED
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.external_event import append_at_rest
from substrate.kernel.runtime import Runtime
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

RULING_6 = "ruling 6; fixed by B9"


class Note(Struct, frozen=True):
    text: str


async def _finalised(root: Path) -> list[dict[str, Any]]:
    paused = await Runtime(root, persistent=True).run(pause_resume_topology)
    assert paused.status == "paused"
    finished = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert finished.status == "finalised"
    envs = list(read_record(root))
    assert envs[-1]["kind"] == RUN_FINALISED
    return envs


async def _delivered_twice(root: Path) -> list[dict[str, Any]]:
    await _finalised(root)
    again = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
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


@pytest.mark.xfail(strict=True, reason=RULING_6)
@pytest.mark.asyncio
async def test_each_run_finalised_closes_a_distinct_run_id(tmp_path: Path) -> None:
    envs = await _delivered_twice(tmp_path / "rec")
    closed = _run_ids_closed(envs)
    assert len(closed) == 2
    assert None not in closed
    assert len(set(closed)) == len(closed)


@pytest.mark.xfail(strict=True, reason=RULING_6)
@pytest.mark.asyncio
async def test_no_frame_of_a_run_follows_its_run_finalised(tmp_path: Path) -> None:
    envs = await _delivered_twice(tmp_path / "rec")
    for index, env in enumerate(envs[:-1]):
        if env["kind"] == RUN_FINALISED:
            assert envs[index + 1]["kind"] == RUN_STARTED, (
                f"frame {envs[index + 1]['seq']} ({envs[index + 1]['kind']}) follows the "
                f"RunFinalised at seq {env['seq']} without a new RunStarted"
            )


@pytest.mark.xfail(strict=True, reason=RULING_6)
@pytest.mark.asyncio
async def test_an_append_to_a_finalised_record_writes_a_new_run_started_first(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    before = await _finalised(root)
    first_run = before[0]["payload"]["run_id"]

    seq = append_at_rest(root, Note(text="after the end"))

    after = list(read_record(root))
    assert after[: len(before)] == before
    added = after[len(before) :]
    assert [e["kind"] for e in added][:2] == [RUN_STARTED, "Note"]
    assert added[0]["payload"]["run_id"] != first_run
    assert added[1]["seq"] == seq
