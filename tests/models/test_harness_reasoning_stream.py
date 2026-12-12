# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    StreamReply,
    StreamText,
    StreamThinking,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)
from substrate.session import UserMessage, session_topology
from examples.tool_loop.calculator import CALCULATOR
from tests.support.session_build import session_config

THINKING = "The user wants a file. Write it, then list the directory."
INTERIM = "Creating a.txt now."
FINAL = "Created a.txt and listed the directory."


def _assistant(*parts: dict[str, Any]) -> str:
    return json.dumps({"type": "assistant", "message": {"content": list(parts)}})


CLAUDE_LINES = [
    json.dumps({"type": "system", "subtype": "init"}),
    _assistant({"type": "thinking", "thinking": THINKING, "signature": "sig"}),
    _assistant({"type": "text", "text": INTERIM}),
    _assistant({"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {"command": "ls"}}),
    json.dumps(
        {
            "type": "user",
            "message": {
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "toolu_1",
                        "content": "a.txt",
                        "is_error": False,
                    }
                ]
            },
        }
    ),
    json.dumps(
        {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "result": FINAL,
            "usage": {"input_tokens": 5, "output_tokens": 9},
        }
    ),
]


def test_claude_parser_yields_thinking_text_call_result_and_usage_in_order() -> None:
    parser = parser_for(CLAUDE_STREAM_JSON)
    items: list[Any] = []
    for line in CLAUDE_LINES:
        items += parser.feed(line)
    assert items == [
        StreamThinking(THINKING),
        StreamText(INTERIM),
        StreamToolCall(call_id="toolu_1", tool="Bash", args={"command": "ls"}),
        StreamToolResult(call_id="toolu_1", ok=True, output="a.txt"),
        StreamUsage(prompt_tokens=5, completion_tokens=9, context_window=None),
    ]
    assert parser.final_text == FINAL


def test_claude_parser_skips_an_empty_thinking_part_and_reads_text_only_from_assistant() -> None:
    parser = parser_for(CLAUDE_STREAM_JSON)
    assert parser.feed(_assistant({"type": "thinking", "thinking": "", "signature": "s"})) == []
    user_text = json.dumps(
        {"type": "user", "message": {"content": [{"type": "text", "text": "hi"}]}}
    )
    assert parser.feed(user_text) == []


def test_cursor_parser_reads_thinking_deltas_and_assistant_text() -> None:
    parser = parser_for(CURSOR_STREAM_JSON)
    delta = {"type": "thinking", "subtype": "delta", "text": "Plan. "}
    done = {"type": "thinking", "subtype": "completed"}
    assert parser.feed(json.dumps(delta)) == [StreamThinking("Plan. ")]
    assert parser.feed(json.dumps(done)) == []
    assert parser.feed(_assistant({"type": "text", "text": INTERIM})) == [StreamText(INTERIM)]


def test_codex_parser_reads_interim_agent_messages_and_invents_no_thinking() -> None:
    parser = parser_for(CODEX_JSON)
    message = {
        "type": "item.completed",
        "item": {"id": "i0", "type": "agent_message", "text": INTERIM},
    }
    started = {"type": "item.started", "item": {"id": "i1", "type": "agent_message", "text": ""}}
    assert parser.feed(json.dumps(message)) == [StreamText(INTERIM)]
    assert parser.feed(json.dumps(started)) == []
    assert parser.final_text == INTERIM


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
