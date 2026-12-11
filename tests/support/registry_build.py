# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from substrate.session import UserMessage, session_topology
from substrate.session.registry import SessionManifest, SessionRegistry
from tests.support.session_build import session_config


def build_registry(tmp_path: Path, responder: Any, **config_overrides: Any) -> SessionRegistry:
    def factory(manifest: SessionManifest, first_turn_user_message: Any = None) -> Any:
        continued = (
            json.loads(Path(manifest.continued_session).read_text(encoding="utf-8"))
            if manifest.continued_session
            else None
        )
        return session_topology(
            config=session_config(
                driver=responder,
                seed=manifest.seed,
                tools={},
                turn_max_steps=4,
                session_id=manifest.session_id,
                workspace_path=manifest.workspace,
                first_turn_user_message=first_turn_user_message,
                continued_session=continued,
                **config_overrides,
            )
        )

    return SessionRegistry(base=tmp_path / "sessions", session_topology_factory=factory)


def run_turn(
    registry: SessionRegistry,
    session_id: str,
    text: str,
    timeout: float | None = None,
    **turn_kwargs: Any,
) -> Any:
    def build(_m: SessionManifest, _root: Path) -> UserMessage:
        return UserMessage(
            text=text,
            turn_index=registry.next_turn_index(session_id),
            assembled_prompt=text,
            slash_source="user",
        )

    return registry.turn_sync(
        session_id, resume_event_builder=build, timeout_seconds=timeout, **turn_kwargs
    )
