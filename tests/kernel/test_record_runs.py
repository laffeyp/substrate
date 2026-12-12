# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import asyncio
import threading
import time
from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.live import attach
from substrate.kernel.log.record import read_record
from substrate.kernel.runtime import Runtime
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

B8 = "card building blocks B8: follow() stops at the first RunFinalised"


@pytest.mark.xfail(strict=True, reason=B8)
@pytest.mark.asyncio
async def test_a_follower_started_before_the_first_run_receives_every_frame_of_both_runs(
    tmp_path: Path,
) -> None:
    """A follower attached before run one of a record resumed after its RunFinalised yields all frames of both runs."""
    root = tmp_path / "rec"
    received: list[dict[str, Any]] = []
    follower = attach(root, poll_ms=1)
    thread = threading.Thread(
        target=lambda: [received.append(env) for env in follower.follow()], daemon=True
    )
    thread.start()

    paused = await Runtime(root, persistent=True).run(pause_resume_topology)
    assert paused.status == "paused"
    finished = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert finished.status == "finalised"
    again = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert again.status == "finalised"

    expected = [env["seq"] for env in read_record(root)]
    deadline = time.monotonic() + 5.0
    while len(received) < len(expected) and thread.is_alive() and time.monotonic() < deadline:
        await asyncio.sleep(0.01)

    assert [env["seq"] for env in received] == expected
