# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the stream parsers read thinking, interim text, tool calls and usage."""

from __future__ import annotations

import json
from typing import Any

from substrate_language_models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    CODEX_JSON,
    CURSOR_STREAM_JSON,
    StreamText,
    StreamThinking,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
    parser_for,
)
from substrate.testing_support.claude_harness_lines import (
    CLAUDE_LINES,
    FINAL,
    INTERIM,
    THINKING,
    assistant_line,
)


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
    assert parser.feed(assistant_line({"type": "thinking", "thinking": "", "signature": "s"})) == []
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
    assert parser.feed(assistant_line({"type": "text", "text": INTERIM})) == [StreamText(INTERIM)]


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
