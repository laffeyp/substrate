# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a follower attached before the first run gets every frame of every run."""

from __future__ import annotations

import asyncio
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import pytest

from substrate.record.record_reader import read_record
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology


FOLLOW_RECORD = """
import sys
from substrate.record.live import attach

follower = attach(sys.argv[1], poll_ms=1)
print("ready", flush=True)
for frame in follower.follow():
    print(frame["seq"], flush=True)
"""


@asynccontextmanager
async def following_record(root: Path) -> AsyncIterator[asyncio.subprocess.Process]:
    process = await asyncio.create_subprocess_exec(
        sys.executable, "-u", "-c", FOLLOW_RECORD, str(root), stdout=asyncio.subprocess.PIPE
    )
    try:
        assert process.stdout is not None
        async with asyncio.timeout(5.0):
            assert await process.stdout.readline() == b"ready\n"
        yield process
    finally:
        if process.returncode is None:
            process.kill()
        waiter = asyncio.create_task(process.wait())
        cancellation = None
        while not waiter.done():
            try:
                await asyncio.shield(waiter)
            except asyncio.CancelledError as error:
                cancellation = error
        waiter.result()
        if cancellation is not None:
            raise cancellation


@pytest.mark.asyncio
async def test_a_follower_started_before_the_first_run_receives_every_frame_of_both_runs(
    tmp_path: Path,
) -> None:
    root = tmp_path / "rec"
    received: list[int] = []
    async with following_record(root) as process:
        paused = await Runtime(root, persistent=True).run(pause_resume_topology)
        assert paused.status == "paused"
        finished = await Runtime(root, persistent=True).resume_with(
            pause_resume_topology,
            Initial(approver, ApprovalGranted(approved=True)),
        )
        assert finished.status == "finalised"
        again = await Runtime(root, persistent=True).resume_with(
            pause_resume_topology,
            Initial(approver, ApprovalGranted(approved=True)),
        )
        assert again.status == "finalised"

        expected = [env["seq"] for env in read_record(root)]
        assert process.stdout is not None
        async with asyncio.timeout(5.0):
            while len(received) < len(expected):
                line = await process.stdout.readline()
                assert line, "record follower exited before receiving every frame"
                received.append(int(line))

    assert process.returncode is not None
    received.extend(int(line) for line in (await process.stdout.read()).splitlines())
    assert received == expected


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", [AssertionError, RuntimeError, asyncio.CancelledError])
async def test_a_record_follower_is_stopped_when_its_owner_raises(
    tmp_path: Path, failure: type[BaseException]
) -> None:
    with pytest.raises(failure, match="owner stopped"):
        async with following_record(tmp_path / "rec") as process:
            assert process.returncode is None
            raise failure("owner stopped")

    assert process.returncode is not None


@pytest.mark.asyncio
async def test_cancellation_waits_for_the_record_follower_to_exit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    waiting = asyncio.Event()
    release = asyncio.Event()
    owned: list[asyncio.subprocess.Process] = []

    async def owner() -> None:
        async with following_record(tmp_path / "rec") as process:
            owned.append(process)
            wait = process.wait

            async def held_wait() -> int:
                waiting.set()
                await release.wait()
                return await wait()

            monkeypatch.setattr(process, "wait", held_wait)

    task = asyncio.create_task(owner())
    cancelled = False
    try:
        async with asyncio.timeout(5.0):
            await waiting.wait()
        task.cancel()
        await asyncio.sleep(0)
        assert not task.done()
    finally:
        release.set()
        try:
            await task
        except asyncio.CancelledError:
            cancelled = True
    assert cancelled
    assert owned[0].returncode is not None
