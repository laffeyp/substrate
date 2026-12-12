# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""UI sprint 101: what a failed turn leaves behind.

A turn that raised (here: a timeout the caller chose) left the manifest at the previous turn's
`parked` and the cached turn counter unadvanced, though the record already held the failed turn's
UserMessage, so the next turn reused its turn_index. A timeout also cancelled the whole run task, so
the record stopped mid-turn with no word of why. Now a caller's timeout cancels the live producers
the way the user's interrupt does, and the turn parks. turn_sync has no default time limit.
"""

from __future__ import annotations

import asyncio
import inspect
from pathlib import Path

import pytest

from substrate.kernel.kinds import PRODUCER_CANCELLED
from substrate.kernel.log.record_reader import read_record
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session.registry import SessionRegistry, SessionStatus
from substrate.agents.testing.responders import arespond_respond_to
from tests.support.registry_build import build_registry, run_turn


class _SlowOnCue(DeterministicResponder):
    """Sleeps on the first prompt that mentions SLOW (later prompts carry it in their history)."""

    slept = False
    respond = arespond_respond_to

    async def arespond(self, prompt: str) -> str:
        if "SLOW" in prompt and not self.slept:
            self.slept = True
            await asyncio.sleep(30)
        return self._canned(prompt)


def test_turn_sync_has_no_default_time_limit() -> None:
    default = inspect.signature(SessionRegistry.turn_sync).parameters["timeout_seconds"].default
    assert default is None


def test_a_failed_turn_leaves_honest_status_and_turn_index(tmp_path: Path) -> None:
    reg = build_registry(tmp_path, _SlowOnCue(seed=0))
    sid = reg.create(
        session_id="s_0123456789abcdef",
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="",
    ).session_id
    m, _ = run_turn(reg, sid, "first")
    assert m.status == SessionStatus.PARKED

    with pytest.raises(TimeoutError):
        run_turn(reg, sid, "SLOW second", timeout=1.0)

    after = reg.get(sid)
    assert after is not None and after.status == SessionStatus.PARKED
    envs = list(read_record(Path(after.record_root)))
    cancelled = [e for e in envs if e["kind"] == PRODUCER_CANCELLED]
    assert cancelled and cancelled[-1]["payload"].get("cause") == "timeout", (
        "the record says the turn was stopped and why"
    )
    assert envs[-1]["kind"] != "substrate.ProducerStarted", "the record does not stop mid-turn"
    m3, root = run_turn(reg, sid, "third")
    assert m3.status == SessionStatus.PARKED
    indexes = [e["payload"]["turn_index"] for e in read_record(root) if e["kind"] == "UserMessage"]
    assert indexes == [0, 1, 2], f"turn indexes on the record: {indexes}"
