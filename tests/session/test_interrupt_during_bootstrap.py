# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.constants import PRODUCER_CANCELLED, PRODUCER_STARTED
from substrate.kernel.log.record import read_record
from substrate.kernel.runtime import Runtime
from substrate.models import DeterministicResponder
from substrate.session import UserMessage, session_topology
from substrate.session.registry import SessionManifest, SessionRegistry
from tests.support.session_build import session_config


@pytest.fixture
def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> Iterator[set[str]]:
    kinds: set[str] = set()
    flush = Runtime._flush_scheduled

    def flush_then_cancel(self: Runtime) -> None:
        before = set(self.live_instances())
        flush(self)
        for inst in set(self.live_instances()) - before:
            if self.live_instances().get(inst) in kinds:
                self.cancel_producer(inst, cause="external", caller="test:bootstrap-esc")

    monkeypatch.setattr(Runtime, "_flush_scheduled", flush_then_cancel)
    yield kinds


def _registry(tmp_path: Path) -> SessionRegistry:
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

    return SessionRegistry(base=tmp_path / "sessions", session_topology_factory=factory)


def test_a_turn_interrupted_during_its_bootstrap_ends_interrupted(
    tmp_path: Path, cancel_on_creation: set[str]
) -> None:
    reg = _registry(tmp_path)
    session_id = "s_00000000000000c1"
    manifest = reg.create(
        session_id=session_id,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="SEED",
        make_repository=False,
    )

    def build(_m: SessionManifest, _root: Path, text: str = "first") -> UserMessage:
        return UserMessage(
            text=text,
            turn_index=reg.next_turn_index(session_id),
            assembled_prompt=text,
            slash_source="user",
        )

    reg.turn_sync(session_id, resume_event_builder=build)
    cancel_on_creation.add("model")
    final, _root = reg.turn_sync(
        session_id, resume_event_builder=lambda m, r: build(m, r, "second"), timeout_seconds=30
    )
    events = list(read_record(manifest.record_root))
    tail = [e["kind"] for e in events[-6:]]
    assert tail == [
        PRODUCER_STARTED,
        PRODUCER_CANCELLED,
        "substrate.TriggerFired",
        PRODUCER_STARTED,
        "Returned",
        "substrate.TerminationMatched",
    ]
    assert events[-2]["payload"]["reason"] == "interrupted"
    assert final.status == "parked"
    cancel_on_creation.clear()
    reg.turn_sync(
        session_id, resume_event_builder=lambda m, r: build(m, r, "third"), timeout_seconds=30
    )
    replies = [e for e in read_record(manifest.record_root) if e["kind"] == "ModelReply"]
    assert replies[-1]["payload"]["turn_index"] == 2
