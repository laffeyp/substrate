# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's event kinds; a record names each by its Struct's class name."""

from __future__ import annotations

from typing import Any

from msgspec import Struct


class ToolCall(Struct, frozen=True):
    call_id: str
    tool: str
    args: list[Any]
    step: int


class ToolResult(Struct, frozen=True):
    call_id: str
    tool: str
    output: Any
    step: int
    ok: bool = True
    error: str = ""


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


FINAL_ANSWER: str = FinalAnswer.__name__
TOOL_CALL: str = ToolCall.__name__
TOOL_RESULT: str = ToolResult.__name__
