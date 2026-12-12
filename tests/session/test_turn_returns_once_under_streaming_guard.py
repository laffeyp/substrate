# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.session import UserMessage, session_topology
from examples.tool_loop.calculator import CALCULATOR
from tests.support.session_build import session_config

THINKING = "The user wants 2 + 3. The calculator tool is the safe way to add them."
ANSWER = "The sum is 5."
_MODEL_FRAMES = ("ModelThinking", "ModelReplyFragment")


class _ScriptedDriver:
    system_channel = True
    name = "scripted-guard-driver"

    def __init__(self) -> None:
        self.calls = 0

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.calls += 1
        usage = ModelUsage(
            model=self.name,
            prompt_tokens=len(request.prompt.split()),
            completion_tokens=1,
            wall_ms=0,
            estimated=True,
        )
        if self.calls == 1:
            call = json.dumps({"name": "add", "arguments": {"a": 2, "b": 3}})
            return ModelResponse(text=call, usage=usage, thinking=THINKING)
        return ModelResponse(text=ANSWER, usage=usage)


def _run_turn(tmp_path: Path) -> tuple[_ScriptedDriver, list[dict[str, Any]]]:
    driver = _ScriptedDriver()
    topo = session_topology(
        config=session_config(
            driver=driver,
            driver_name=driver.name,
            tools=dict(CALCULATOR),
            session_id="s_turn_guard",
            workspace_path=str(tmp_path),
            language=True,
            first_turn_user_message=UserMessage(
                text="add 2 and 3", turn_index=0, assembled_prompt="", slash_source="chat"
            ),
        )
    )
    root = tmp_path / "record"
    asyncio.run(Runtime(root).run(topo, name="session"))
    return driver, list(read_record(root, resolve_blobs=True))


def _kinds(envs: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [e for e in envs if e["kind"] == kind]


def test_a_thinking_tool_turn_returns_once_with_one_language_pass(tmp_path: Path) -> None:
    driver, envs = _run_turn(tmp_path)
    kinds = [e["kind"] for e in envs]
    assert driver.calls == 2, f"the scripted turn needs exactly two model calls; kinds={kinds}"

    (user,) = _kinds(envs, "UserMessage")
    assert user["payload"]["turn_index"] == 0
    first_model_seq = min(
        e["seq"]
        for e in envs
        if e["kind"] in ("PromptComposed", "ModelReply", "ToolCall", *_MODEL_FRAMES)
    )
    assert user["seq"] < first_model_seq

    returned = _kinds(envs, "Returned")
    assert len(returned) == 1, f"expected one Returned, got {len(returned)}; kinds={kinds}"
    assert returned[0]["payload"] == {"turn_index": 0, "reason": "replied", "detail": ""}

    fired = [
        e
        for e in _kinds(envs, "substrate.TriggerFired")
        if e["payload"]["trigger_id"] == "language-on-reply"
    ]
    assert len(fired) == 1, f"expected one language-on-reply firing, got {len(fired)}"
    started = [
        e
        for e in _kinds(envs, "substrate.ProducerStarted")
        if e["payload"]["producer"]["kind"] == "language"
    ]
    assert len(started) == 1, f"expected one language run, got {len(started)}"
    profiles = [e["payload"] for e in _kinds(envs, "LanguageProfile")]
    assert [p["stream"] for p in profiles].count("user") == 1
    assert [p["stream"] for p in profiles].count("model") == 2
    finals = [p for p in profiles if p["stream"] == "relation" and p["pairing"] == "final"]
    assert len(finals) == 1

    replies = _kinds(envs, "ModelReply")
    assert [(r["payload"]["step"], r["payload"]["stop_reason"]) for r in replies] == [
        (0, "tool_use"),
        (1, "end_turn"),
    ]
    assert len(_kinds(envs, "ToolCall")) == 1
    (result,) = _kinds(envs, "ToolResult")
    assert result["payload"]["ok"] is True

    terminal = replies[-1]
    assert terminal["payload"]["text"] == ANSWER
    assert fired[0]["seq"] > terminal["seq"]
    assert returned[0]["seq"] > fired[0]["seq"]
    assert returned[0]["seq"] > terminal["seq"]

    before_terminal = [e["kind"] for e in envs if e["seq"] < terminal["seq"]]
    assert "Returned" not in before_terminal
    assert "LanguageProfile" not in before_terminal

    frames = [e for e in envs if e["kind"] in _MODEL_FRAMES]
    assert frames, "the scripted driver produced thinking, so at least one frame must be recorded"
    for frame in frames:
        assert frame["seq"] < returned[0]["seq"]
        step_reply = next(r for r in replies if r["payload"]["step"] == frame["payload"]["step"])
        assert frame["seq"] < step_reply["seq"]
