# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The descent-scope interrupt reaches a child's runtime through the registry's running handle.

A delegate child runs through `SessionRegistry.turn_sync`, so the registry holds its `TurnHandle`
in `_running_handles`. `running_handle_at(record_root)` reaches that handle by the child's record
path (a relative and an absolute spelling find the same one), and `interrupt(parent, record_root=
child_root)` cancels the child's run on the child's loop. No `Runtime` publishes itself in a
process-global map (card 448).
"""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.kernel.runtime import Runtime
from substrate.session import UserMessage, session_topology
from substrate.session.registry import (
    PENDING_INTERRUPT,
    SessionManifest,
    SessionRegistry,
    TurnHandle,
)
from tests.support.session_build import session_config

PARENT = "s_00000000000000a1"
CHILD = "s_00000000000000a2"


def _registry(tmp_path: Path) -> tuple[SessionRegistry, dict[str, SessionManifest]]:
    def factory(manifest: SessionManifest, first_turn_user_message: Any = None) -> Any:
        return session_topology(
            config=session_config(
                driver=DeterministicResponder(seed=0),
                driver_context_tokens=100_000,
                seed="SEED",
                tools={},
                turn_max_steps=4,
                session_id=manifest.session_id,
                workspace_path=manifest.workspace,
                first_turn_user_message=first_turn_user_message,
            )
        )

    reg = SessionRegistry(base=tmp_path / "sessions", session_topology_factory=factory)
    manifests = {}
    for sid in (PARENT, CHILD):
        manifests[sid] = reg.create(
            session_id=sid,
            name=None,
            driver="deterministic",
            workspace=str(tmp_path / f"ws-{sid}"),
            workspace_shape="flat",
            bundle=None,
            seed="SEED",
            make_repository=False,
        )
        reg.turn_sync(sid, resume_event_builder=_message(reg, sid, "first"))
    return reg, manifests


def _message(reg: SessionRegistry, sid: str, text: str) -> Any:
    def build(_m: SessionManifest, _root: Path) -> UserMessage:
        return UserMessage(
            text=text,
            turn_index=reg.next_turn_index(sid),
            assembled_prompt=text,
            slash_source="user",
        )

    return build


def _last_reason(manifest: SessionManifest) -> str:
    events = list(read_record(manifest.record_root))
    returned = [e for e in events if e["kind"] == "Returned"]
    return str(returned[-1]["payload"]["reason"])


def test_interrupting_a_child_by_record_root_cancels_the_childs_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reg, manifests = _registry(tmp_path)
    child_manifest = manifests[CHILD]
    bootstrap = Runtime._resume_bootstrap

    def slow_bootstrap(self: Runtime, reg_: Any, resume_event: Any) -> None:
        time.sleep(1.5)  # both turns hold a live loop while the descent interrupt lands
        bootstrap(self, reg_, resume_event)

    monkeypatch.setattr(Runtime, "_resume_bootstrap", slow_bootstrap)
    answers: list[Any] = []
    child_runtime: list[Runtime] = []

    def esc() -> None:
        for _ in range(500):
            ph, ch = reg._running_handles.get(PARENT), reg._running_handles.get(CHILD)
            if (
                ph is not None
                and ph.loop is not None
                and ch is not None
                and ch.runtime is not None
                and ch.runtime.loop is not None
            ):
                break
            time.sleep(0.01)
        handle = reg.running_handle_at(child_manifest.record_root)
        assert handle is reg._running_handles[CHILD]
        assert handle.runtime is not None
        child_runtime.append(handle.runtime)
        answers.append(reg.interrupt(PARENT, record_root=child_manifest.record_root))

    child = threading.Thread(
        target=lambda: reg.turn_sync(
            CHILD, resume_event_builder=_message(reg, CHILD, "second"), timeout_seconds=30
        )
    )
    esc_thread = threading.Thread(target=esc)
    child.start()
    parent_turn = threading.Thread(
        target=lambda: reg.turn_sync(
            PARENT, resume_event_builder=_message(reg, PARENT, "second"), timeout_seconds=30
        )
    )
    parent_turn.start()
    esc_thread.start()
    for t in (child, parent_turn, esc_thread):
        t.join()
    assert answers == [PENDING_INTERRUPT]
    assert _last_reason(child_manifest) == "interrupted"
    assert _last_reason(manifests[PARENT]) != "interrupted"


def test_a_record_root_with_no_running_handle_answers_none(tmp_path: Path) -> None:
    reg, manifests = _registry(tmp_path)
    parent = TurnHandle()
    parent.runtime = object()  # type: ignore[assignment]  # only presence is read before the descent
    parent.loop = object()  # type: ignore[assignment]
    reg._running_handles[PARENT] = parent
    try:
        assert reg.running_handle_at(manifests[CHILD].record_root) is None
        assert reg.interrupt(PARENT, record_root=manifests[CHILD].record_root) is None
        assert reg.running_handle_at(tmp_path / "never-started") is None
    finally:
        reg._running_handles.pop(PARENT, None)


def test_a_child_handle_whose_runtime_is_not_yet_made_answers_none(tmp_path: Path) -> None:
    reg, manifests = _registry(tmp_path)
    parent = TurnHandle()
    parent.runtime = object()  # type: ignore[assignment]
    parent.loop = object()  # type: ignore[assignment]
    child = TurnHandle()
    child.record_root_key = str(Path(manifests[CHILD].record_root).resolve())
    reg._running_handles[PARENT] = parent
    reg._running_handles[CHILD] = child
    try:
        assert reg.interrupt(PARENT, record_root=manifests[CHILD].record_root) is None
    finally:
        reg._running_handles.pop(PARENT, None)
        reg._running_handles.pop(CHILD, None)


def test_a_relative_and_an_absolute_root_reach_the_same_handle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reg, manifests = _registry(tmp_path)
    root = Path(manifests[CHILD].record_root)
    handle = TurnHandle()
    handle.record_root_key = str(root.resolve())
    reg._running_handles[CHILD] = handle
    try:
        monkeypatch.chdir(root.parent)
        assert reg.running_handle_at(root) is handle
        assert reg.running_handle_at(root.name) is handle
    finally:
        reg._running_handles.pop(CHILD, None)
