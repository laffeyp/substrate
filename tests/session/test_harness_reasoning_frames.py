# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from examples.tool_loop.calculator import CALCULATOR
from substrate.agents.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    StreamReply,
    parser_for,
)
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.session import UserMessage, session_topology
from tests.support.claude_harness_lines import CLAUDE_LINES, FINAL, INTERIM, THINKING
from tests.support.session_build import session_config


class _ScriptedHarness:
    system_channel = False
    name = "scripted-harness"
    stream_format = CLAUDE_STREAM_JSON

    def __init__(self, lines: list[str]) -> None:
        self.lines = lines

    async def respond(self, request: Any) -> Any:
        raise AssertionError("a harness driver must take the streaming path")

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]:
        parser = parser_for(self.stream_format)
        for line in self.lines:
            await asyncio.sleep(0.02)
            for item in parser.feed(line):
                yield item
        assert parser.final_text is not None
        yield StreamReply(parser.final_text)


def _run(tmp_path: Path, driver: Any) -> list[dict[str, Any]]:
    topo = session_topology(
        config=session_config(
            driver=driver,
            driver_name="scripted-harness",
            tools=dict(CALCULATOR),
            session_id="s_harness_reasoning",
            workspace_path=str(tmp_path),
            first_turn_user_message=UserMessage(
                text="make a.txt", turn_index=0, assembled_prompt="", slash_source="chat"
            ),
        )
    )
    root = tmp_path / "record"
    asyncio.run(Runtime(root).run(topo, name="session"))
    return list(read_record(root, resolve_blobs=True))


def _of(envs: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [e for e in envs if e["kind"] == kind]


def _shape(frames: list[dict[str, Any]]) -> list[tuple[str, int, bool]]:
    return [(f["payload"]["chunk"], f["payload"]["offset"], f["payload"]["eof"]) for f in frames]


def test_a_claude_harness_turn_records_thinking_and_reply_frames_before_its_one_reply(
    tmp_path: Path,
) -> None:
    envs = _run(tmp_path, _ScriptedHarness(CLAUDE_LINES))

    thinking = _of(envs, "ModelThinking")
    fragments = _of(envs, "ModelReplyFragment")
    assert _shape(thinking) == [(THINKING, 0, False), ("", len(THINKING), True)]
    assert _shape(fragments) == [(INTERIM, 0, False), ("", len(INTERIM), True)]
    assert len({f["t"] for f in thinking + fragments}) > 1
    for f in thinking + fragments:
        assert set(f["payload"]) == {"chunk", "offset", "eof", "turn_index", "step"}
        assert (f["payload"]["turn_index"], f["payload"]["step"]) == (0, 0)

    (call,) = _of(envs, "HarnessToolCall")
    (result,) = _of(envs, "HarnessToolResult")
    assert (call["payload"]["tool"], result["payload"]["output"]) == ("Bash", "a.txt")
    assert thinking[0]["seq"] < fragments[0]["seq"] < call["seq"] < result["seq"]

    (reply,) = _of(envs, "ModelReply")
    assert reply["payload"]["text"] == FINAL
    assert reply["payload"]["stop_reason"] == "end_turn"
    assert reply["payload"]["usage"]["prompt_tokens"] == 5
    assert reply["payload"]["usage"]["completion_tokens"] == 9
    assert reply["payload"]["usage"]["estimated"] is False
    assert all(f["seq"] < reply["seq"] for f in thinking + fragments)

    (returned,) = _of(envs, "Returned")
    assert returned["payload"]["reason"] == "replied"
    assert returned["seq"] > reply["seq"]
    assert "ToolCall" not in [e["kind"] for e in envs]


def test_a_harness_stream_with_no_interim_thinking_records_no_thinking_frames(
    tmp_path: Path,
) -> None:
    lines = [CLAUDE_LINES[0], *CLAUDE_LINES[3:]]
    envs = _run(tmp_path, _ScriptedHarness(lines))

    assert _of(envs, "ModelThinking") == []
    assert _of(envs, "ModelReplyFragment") == []
    (reply,) = _of(envs, "ModelReply")
    assert reply["payload"]["text"] == FINAL
    assert len(_of(envs, "Returned")) == 1
