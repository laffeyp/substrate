# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import asyncio
import threading
from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.external_event import RecordNotAtRestError
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session import FileWritten, SessionEndRequested, UserMessage, session_topology
from substrate.session.registry import (
    SessionManifest,
    SessionRegistry,
    SessionStatus,
    scan_record_status,
)
from substrate.agents.testing.responders import arespond_respond_to
from tests.support.session_build import session_config


class _HoldsOnCue(DeterministicResponder):
    respond = arespond_respond_to

    def __init__(self) -> None:
        super().__init__(seed=0)
        self.entered = threading.Event()
        self.release = threading.Event()

    async def arespond(self, prompt: str) -> str:
        if "HOLD" in prompt and not self.release.is_set():
            self.entered.set()
            await asyncio.to_thread(self.release.wait, 30)
        return self._canned(prompt)


def _registry(tmp_path: Path, responder: DeterministicResponder) -> SessionRegistry:
    def factory(manifest: SessionManifest, first_turn_user_message: Any = None) -> Any:
        return session_topology(
            config=session_config(
                driver=responder,
                seed=manifest.seed,
                tools={},
                turn_max_steps=4,
                session_id=manifest.session_id,
                workspace_path=manifest.workspace,
                first_turn_user_message=first_turn_user_message,
            )
        )

    return SessionRegistry(base=tmp_path / "sessions", session_topology_factory=factory)


def _create(reg: SessionRegistry, tmp_path: Path) -> str:
    return reg.create(
        session_id="s_0123456789abcdef",
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="",
    ).session_id


def _turn(reg: SessionRegistry, session_id: str, text: str) -> Any:
    def build(_m: SessionManifest, _root: Path) -> UserMessage:
        return UserMessage(
            text=text,
            turn_index=reg.next_turn_index(session_id),
            assembled_prompt=text,
            slash_source="user",
        )

    return reg.turn_sync(session_id, resume_event_builder=build)


_EDIT = FileWritten(path="a.py", old_text="x = 1\n", new_text="x = 2\n", view="editor")


def test_between_turns_the_edit_is_appended_and_the_session_stays_parked(tmp_path: Path) -> None:
    reg = _registry(tmp_path, DeterministicResponder(seed=0))
    session_id = _create(reg, tmp_path)
    with pytest.raises(RecordNotAtRestError):
        reg.append_event(session_id, _EDIT)

    _, root = _turn(reg, session_id, "first")
    out = reg.append_event(session_id, _EDIT)
    assert out["written"] == "at_rest"
    envs = list(read_record(root))
    assert envs[out["seq"]]["kind"] == "FileWritten"
    assert envs[out["seq"]]["payload"] == {
        "path": "a.py",
        "old_text": "x = 1\n",
        "new_text": "x = 2\n",
        "view": "editor",
    }
    assert scan_record_status(root) == SessionStatus.PARKED

    m2, _ = _turn(reg, session_id, "second")
    assert m2.status == SessionStatus.PARKED
    indexes = [e["payload"]["turn_index"] for e in read_record(root) if e["kind"] == "UserMessage"]
    assert indexes == [0, 1]


@pytest.mark.xfail(
    strict=True,
    reason="ruling 6: a save into an ended session reaches the record; fixed by O-18",
)
def test_an_edit_on_an_ended_session_reaches_the_record_as_the_next_run(tmp_path: Path) -> None:
    reg = _registry(tmp_path, DeterministicResponder(seed=0))
    session_id = _create(reg, tmp_path)
    _turn(reg, session_id, "first")
    ended, root = reg.turn_sync(
        session_id, resume_event=SessionEndRequested(session_id=session_id, source="test")
    )
    assert ended.status == SessionStatus.ENDED
    before = list(read_record(root))

    reg.append_event(session_id, _EDIT)

    after = list(read_record(root))
    added = after[len(before) :]
    assert added and added[0]["kind"] == "substrate.RunStarted"
    assert added[0]["payload"]["previous_run_id"] is not None


def test_during_a_turn_the_edit_goes_through_the_live_run(tmp_path: Path) -> None:
    responder = _HoldsOnCue()
    reg = _registry(tmp_path, responder)
    session_id = _create(reg, tmp_path)
    _turn(reg, session_id, "first")

    done: dict[str, Any] = {}
    worker = threading.Thread(target=lambda: done.update(r=_turn(reg, session_id, "HOLD second")))
    worker.start()
    try:
        assert responder.entered.wait(30), "the second turn's model step started"
        out = reg.append_event(session_id, _EDIT)
    finally:
        responder.release.set()
        worker.join(60)
    assert out == {"written": "live", "seq": None}
    m2, root = done["r"]
    assert m2.status == SessionStatus.PARKED
    envs = list(read_record(root))
    kinds = [e["kind"] for e in envs]
    second = [i for i, e in enumerate(envs) if e["kind"] == "UserMessage"][1]
    edit = kinds.index("FileWritten")
    returned = [i for i, k in enumerate(kinds) if k == "Returned"][1]
    assert second < edit < returned, "the edit is inside the second turn"
    assert envs[edit]["producer"] is None
