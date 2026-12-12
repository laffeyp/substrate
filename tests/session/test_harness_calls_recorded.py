# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import asyncio
from pathlib import Path

from examples.tool_loop.calculator import CALCULATOR
from substrate.agents.command_line.stream_parsers import CURSOR_STREAM_JSON
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.session import UserMessage, session_topology
from tests.support.harness_stream_replay import replaying
from tests.support.session_build import session_config


def test_a_session_turn_records_the_harness_calls(tmp_path: Path) -> None:
    root = tmp_path / "record"
    um = UserMessage(text="make a.txt", turn_index=0, assembled_prompt="", slash_source="chat")
    topo = session_topology(
        config=session_config(
            driver=replaying("cursor.jsonl", CURSOR_STREAM_JSON),
            driver_name="cursor-agent",
            driver_context_tokens=100_000,
            seed="SEED",
            tools=dict(CALCULATOR),
            session_id="s_283",
            workspace_path=str(tmp_path),
            first_turn_user_message=um,
        )
    )
    asyncio.run(Runtime(root, persistent=True).run(topo, name="session"))
    events = list(read_record(root, resolve_blobs=True))
    kinds = [e["kind"] for e in events]
    calls = [e["payload"] for e in events if e["kind"] == "HarnessToolCall"]
    results = [e["payload"] for e in events if e["kind"] == "HarnessToolResult"]
    assert [(c["tool"], c["turn_index"]) for c in calls] == [("edit", 0), ("shell", 0)]
    assert {r["call_id"] for r in results} == {c["call_id"] for c in calls}
    reply = next(e["payload"] for e in events if e["kind"] == "ModelReply")
    assert reply["text"].endswith("done") and reply["stop_reason"] == "end_turn"
    assert reply["usage"]["estimated"] is False
    # The calls come before the reply, and nothing ran Substrate's own tool producer.
    assert kinds.index("HarnessToolCall") < kinds.index("ModelReply")
    assert "ToolCall" not in kinds and "ToolResult" not in kinds
