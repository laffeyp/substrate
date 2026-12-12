# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K356: `turn_sync` can bound its wait for the session's lock.

The quit's sweep ends every session through `turn_sync`, which waited for the session's lock with
no limit: one turn that never returned held the sweep, and Electron killed the backend at 45 s
(review 2026-11-18, § 3.2). With `lock_timeout_seconds` the wait ends with `SessionBusy`.
"""

from __future__ import annotations

import threading
import time
from pathlib import Path

import pytest

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session.registry import SessionBusy, SessionRegistry
from tests.support.registry_build import build_registry, run_turn

SID = "s_00000000000000e3"


def _registry(tmp_path: Path) -> SessionRegistry:
    reg = build_registry(tmp_path, DeterministicResponder(seed=0), driver_context_tokens=100_000)
    reg.create(
        session_id=SID,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="SEED",
        make_repository=False,
    )
    return reg


@pytest.mark.timeout(10)
def test_a_held_lock_ends_the_wait_with_session_busy(tmp_path: Path) -> None:
    reg = _registry(tmp_path)
    lock = reg._turn_threading_locks.setdefault(SID, threading.Lock())
    lock.acquire()  # a turn that never returns holds it
    try:
        t0 = time.monotonic()
        with pytest.raises(SessionBusy):
            run_turn(reg, SID, "hello", lock_timeout_seconds=0.5)
        assert 0.4 <= time.monotonic() - t0 < 3.0
    finally:
        lock.release()


def test_a_free_lock_runs_the_turn_and_is_released(tmp_path: Path) -> None:
    reg = _registry(tmp_path)
    run_turn(reg, SID, "hello", lock_timeout_seconds=0.5)
    run_turn(reg, SID, "hello", lock_timeout_seconds=0.5)
    assert reg.next_turn_index(SID) == 2
    assert not reg._turn_threading_locks[SID].locked()
