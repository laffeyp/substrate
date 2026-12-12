# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.ollama.responder import OllamaResponder
from substrate.session import UserMessage, session_topology
from substrate.session.transcript import TURN_EVENT_KINDS
from examples.tool_loop.calculator import CALCULATOR
from tests.support.session_build import session_config

CALL_1 = [
    {"message": {"content": "", "thinking": "The user wants "}, "done": False},
    {"message": {"content": "", "thinking": "2 + 3, so add."}, "done": False},
    {"message": {"content": "Adding ", "thinking": ""}, "done": False},
    {"message": {"content": "them."}, "done": False},
    {
        "message": {
            "content": "",
            "tool_calls": [{"function": {"name": "add", "arguments": {"a": 2, "b": 3}}}],
        },
        "done": True,
        "done_reason": "stop",
        "prompt_eval_count": 40,
        "eval_count": 9,
        "prompt_eval_duration": 2_000_000,
        "eval_duration": 4_000_000,
    },
]
CALL_2 = [
    {"message": {"content": "The sum "}, "done": False},
    {"message": {"content": "is 5."}, "done": False},
    {
        "message": {"content": ""},
        "done": True,
        "done_reason": "stop",
        "prompt_eval_count": 60,
        "eval_count": 5,
        "prompt_eval_duration": 1_000_000,
        "eval_duration": 2_000_000,
    },
]


class _ScriptedOllama(OllamaResponder):
    def __init__(self) -> None:
        super().__init__("scripted-stream", think=True)
        self.calls = 0

    async def astream_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        script = CALL_1 if self.calls == 0 else CALL_2
        self.calls += 1
        for chunk in script:
            await asyncio.sleep(0.02)
            yield dict(chunk)


def _run(tmp_path: Path) -> list[dict[str, Any]]:
    driver = _ScriptedOllama()
    topo = session_topology(
        config=session_config(
            driver=driver,
            driver_name="scripted-stream",
            tools=dict(CALCULATOR),
            session_id="s_native_stream",
            workspace_path=str(tmp_path),
            first_turn_user_message=UserMessage(
                text="add 2 and 3", turn_index=0, assembled_prompt="", slash_source="chat"
            ),
        )
    )
    root = tmp_path / "record"
    asyncio.run(Runtime(root).run(topo, name="session"))
    assert driver.calls == 2
    return list(read_record(root, resolve_blobs=True))


def _of(envs: list[dict[str, Any]], kind: str, step: int | None = None) -> list[dict[str, Any]]:
    return [
        e for e in envs if e["kind"] == kind and (step is None or e["payload"].get("step") == step)
    ]


def test_reply_fragment_is_not_a_turn_event_kind() -> None:
    assert "ModelReplyFragment" not in TURN_EVENT_KINDS
    assert "ModelThinking" not in TURN_EVENT_KINDS


def test_a_native_tools_turn_streams_frames_before_its_terminal_reply(tmp_path: Path) -> None:
    envs = _run(tmp_path)

    thinking = _of(envs, "ModelThinking", 0)
    assert [
        (f["payload"]["chunk"], f["payload"]["offset"], f["payload"]["eof"]) for f in thinking
    ] == [
        ("The user wants ", 0, False),
        ("2 + 3, so add.", 15, False),
        ("", 29, True),
    ]
    fragments = _of(envs, "ModelReplyFragment", 0)
    assert [
        (f["payload"]["chunk"], f["payload"]["offset"], f["payload"]["eof"]) for f in fragments
    ] == [
        ("Adding ", 0, False),
        ("them.", 7, False),
        ("", 12, True),
    ]

    stamps = [f["t"] for f in thinking + fragments]
    assert len(set(stamps)) > 1
    (reply0,) = _of(envs, "ModelReply", 0)
    assert all(f["seq"] < reply0["seq"] for f in thinking + fragments)

    assert reply0["payload"]["text"] == "Adding them."
    assert reply0["payload"]["stop_reason"] == "tool_use"
    assert reply0["payload"]["usage"]["prompt_tokens"] == 40
    assert reply0["payload"]["usage"]["completion_tokens"] == 9
    assert reply0["payload"]["usage"]["wall_ms"] == 6
    assert reply0["payload"]["usage"]["estimated"] is False
    (call,) = _of(envs, "ToolCall")
    assert call["payload"]["tool"] == "add"
    assert call["seq"] > reply0["seq"]

    assert _of(envs, "ModelThinking", 1) == []
    answer = _of(envs, "ModelReplyFragment", 1)
    assert [f["payload"]["chunk"] for f in answer] == ["The sum ", "is 5.", ""]
    assert [f["payload"]["eof"] for f in answer] == [False, False, True]
    (reply1,) = _of(envs, "ModelReply", 1)
    assert reply1["payload"]["text"] == "The sum is 5."
    assert reply1["payload"]["stop_reason"] == "end_turn"
    assert all(f["seq"] < reply1["seq"] for f in answer)

    for f in thinking + fragments + answer:
        assert set(f["payload"]) == {"chunk", "offset", "eof", "turn_index", "step"}
    (returned,) = _of(envs, "Returned")
    assert returned["payload"]["reason"] == "replied"
    assert returned["seq"] > reply1["seq"]
