# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's event kinds; a record names each by its Struct's class name."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from msgspec import Struct


class ToolCallOrigin(StrEnum):
    REPLY = "reply"
    MCP = "mcp"


class ToolCall(Struct, frozen=True):
    call_id: str
    tool: str
    args: list[Any]
    step: int
    origin: str = ToolCallOrigin.REPLY


class ToolResult(Struct, frozen=True):
    call_id: str
    tool: str
    output: Any
    step: int
    ok: bool = True
    error: str = ""
    origin: str = ToolCallOrigin.REPLY


class FinalAnswer(Struct, frozen=True):
    text: str
    steps: int


class ToolProgress(Struct, frozen=True):
    call_id: str
    tool: str
    step: int
    chunk: str
    offset: int
    eof: bool = False


INJECTED_EVENT_KINDS: tuple[type[Struct], ...] = (ToolProgress,)


FINAL_ANSWER: str = FinalAnswer.__name__
TOOL_CALL: str = ToolCall.__name__
TOOL_RESULT: str = ToolResult.__name__
