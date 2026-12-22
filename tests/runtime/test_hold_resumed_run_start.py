# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`hold_resumed_run_start` keeps a resumed run's loop busy before the run reads its record."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from substrate_testing import runtime_faults
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology

HOLD_SECONDS = 2.0


def _resumable_pause() -> Topology:
    return pause_resume_topology


async def _paused_then_resumed(root: Path) -> float:
    await Runtime(root, persistent=True).run(_resumable_pause())
    started = time.monotonic()
    resumed = await Runtime(root, persistent=True).resume_with(
        _resumable_pause(),
        Initial(approver, ApprovalGranted(approved=True)),
    )
    assert resumed.status == "finalised"
    return time.monotonic() - started


async def test_a_resume_waits_the_held_seconds_before_it_continues(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runtime_faults.hold_resumed_run_start(monkeypatch, HOLD_SECONDS)
    assert await _paused_then_resumed(tmp_path / "held") >= HOLD_SECONDS


async def test_a_resume_without_the_hold_does_not_wait(tmp_path: Path) -> None:
    assert await _paused_then_resumed(tmp_path / "free") < HOLD_SECONDS
