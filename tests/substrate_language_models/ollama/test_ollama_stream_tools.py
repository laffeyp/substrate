# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the streamed tool turn of OllamaResponder: deltas, tool calls, usage and truncation."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import pytest

from substrate_language_models.ollama.responder import OllamaResponder
from substrate_language_models.ollama.responder import ToolStreamEvent

TOOL_CALL = {"function": {"name": "add", "arguments": {"a": 2, "b": 3}}}

NDJSON = [
    {"message": {"role": "assistant", "content": "", "thinking": "The user "}, "done": False},
    {"message": {"role": "assistant", "content": "", "thinking": "wants 2 + 3."}, "done": False},
    {"message": {"role": "assistant", "content": "Adding ", "thinking": ""}, "done": False},
    {"message": {"role": "assistant", "content": "now."}, "done": False},
    {
        "message": {"role": "assistant", "content": "", "tool_calls": [TOOL_CALL]},
        "done": True,
        "done_reason": "stop",
        "prompt_eval_count": 41,
        "eval_count": 17,
        "prompt_eval_duration": 3_000_000,
        "eval_duration": 5_000_000,
        "total_duration": 90_000_000,
    },
]


def _scripted(responder: OllamaResponder, lines: list[str]) -> list[tuple[object, ...]]:
    seen: list[tuple[object, ...]] = []

    async def fake(
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        seen.append((prompt, tools, system))
        for line in lines:
            if line.strip():
                chunk: Any = json.loads(line)
                yield chunk

    responder.astream_chat = fake  # type: ignore[method-assign]
    return seen


async def _drain(responder: OllamaResponder) -> list[ToolStreamEvent]:
    tools: list[dict[str, object]] = [{"type": "function", "function": {"name": "add"}}]
    return [ev async for ev in responder.astream_tools("p", tools, system="s")]


async def test_astream_tools_accumulates_deltas_tool_call_and_usage() -> None:
    r = OllamaResponder("m", think=True)
    seen = _scripted(r, [json.dumps(c) for c in NDJSON])
    events = await _drain(r)

    assert [(e.kind, e.text) for e in events[:-1]] == [
        ("thinking", "The user "),
        ("thinking", "wants 2 + 3."),
        ("content", "Adding "),
        ("content", "now."),
    ]
    done = events[-1]
    assert done.kind == "done"
    assert done.message == {
        "content": "Adding now.",
        "thinking": "The user wants 2 + 3.",
        "tool_calls": [TOOL_CALL],
    }
    assert done.usage is not None
    assert done.usage.model == "m"
    assert done.usage.prompt_tokens == 41
    assert done.usage.completion_tokens == 17
    assert done.usage.wall_ms == 8
    assert done.usage.estimated is False
    assert seen == [("p", [{"type": "function", "function": {"name": "add"}}], "s")]


async def test_astream_tools_text_only_turn_has_no_tool_calls() -> None:
    r = OllamaResponder("m")
    _scripted(
        r,
        [
            json.dumps({"message": {"content": "he"}, "done": False}),
            "",
            json.dumps({"message": {"content": "llo"}, "done": False}),
            json.dumps(
                {"message": {"content": ""}, "done": True, "eval_count": 2, "prompt_eval_count": 1}
            ),
        ],
    )
    events = await _drain(r)
    assert [e.kind for e in events] == ["content", "content", "done"]
    assert events[-1].message == {"content": "hello", "thinking": "", "tool_calls": []}
    assert events[-1].usage is not None
    assert events[-1].usage.completion_tokens == 2


async def test_astream_tools_matches_the_blocking_message_for_the_same_output() -> None:
    r = OllamaResponder("m")
    whole = {
        "message": {"role": "assistant", "content": "Adding now.", "tool_calls": [TOOL_CALL]},
        "done": True,
        "done_reason": "stop",
        "prompt_eval_count": 41,
        "eval_count": 17,
        "prompt_eval_duration": 3_000_000,
        "eval_duration": 5_000_000,
    }

    async def blocking(*_: object, **__: object) -> dict[str, object]:
        return whole

    r._async_chat = blocking  # type: ignore[method-assign]
    blocked_msg, blocked_usage = await r.achat_tools_metered("p", [], system="s")

    _scripted(r, [json.dumps(c) for c in NDJSON])
    done = (await _drain(r))[-1]
    assert done.message is not None
    assert done.message["content"] == blocked_msg["content"]
    assert done.message["tool_calls"] == blocked_msg["tool_calls"]
    assert done.usage == blocked_usage


async def test_astream_tools_raises_when_the_reply_is_truncated_at_the_cap() -> None:
    r = OllamaResponder("m")
    _scripted(
        r,
        [
            json.dumps({"message": {"content": "half "}, "done": False}),
            json.dumps(
                {
                    "message": {"content": "an ans"},
                    "done": True,
                    "done_reason": "length",
                    "eval_count": 800,
                    "prompt_eval_count": 10,
                }
            ),
        ],
    )
    with pytest.raises(RuntimeError):
        await _drain(r)
