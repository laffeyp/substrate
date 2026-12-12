# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.session import UserMessage, session_topology
from substrate.agents.testing.responders import plain_respond_to
from tests.support.session_build import session_config


class Capture:
    name = "capture"
    respond = plain_respond_to

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def _reply(self, prompt: str) -> str:
        self.calls.append((prompt, ""))
        return "ok"


def run_turn(root: Path, driver: Capture, text: str, turn_index: int, **settings: Any) -> None:
    slash = settings.pop("slash_source", "chat")
    um = UserMessage(text=text, turn_index=turn_index, assembled_prompt="", slash_source=slash)
    topo = session_topology(
        config=session_config(
            driver=driver,
            driver_name="capture",
            driver_context_tokens=100_000,
            seed="SEED",
            tools={},
            session_id="s_300",
            workspace_path=str(root.parent),
            first_turn_user_message=um if turn_index == 0 else None,
            **settings,
        )
    )
    rt = Runtime(root, persistent=True)
    if turn_index == 0:
        asyncio.run(rt.run(topo, name="session"))
    else:
        asyncio.run(rt.resume(topo, resume_event=um))


def record_events(root: Path) -> list[dict[str, Any]]:
    return list(read_record(root, resolve_blobs=True))


def whole_prompt(call: tuple[str, str]) -> str:
    return call[1] + "\n" + call[0]
