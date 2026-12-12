# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's event kinds; a record names each by its Struct's class name."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from msgspec import Struct


class ToolCallOrigin(StrEnum):
    """ToolCall.origin and ToolResult.origin (session vocabulary § Q.6, K286): who asked for the
    call. Either way Substrate's tool producer runs it and writes its ToolResult."""

    REPLY = "reply"  # the model step's reply asked for it; the next model step reads the result
    MCP = "mcp"  # a harness driver called it over MCP; the result goes back over MCP


class ToolCall(Struct, frozen=True):
    call_id: str
    tool: str
    args: list[Any]  # ints for the calculator; strings (paths, patterns) for the real suite
    step: int
    origin: str = ToolCallOrigin.REPLY  # K286: `reply` or `mcp` (a harness driver's MCP call)


class ToolResult(Struct, frozen=True):
    call_id: str
    tool: str
    output: Any  # int / str / list / dict — whatever the tool returns (RFC-8785-encodable)
    step: int
    ok: bool = True
    error: str = ""
    origin: str = ToolCallOrigin.REPLY  # the origin of the ToolCall this answers


class FinalAnswer(Struct, frozen=True):
    text: str
    steps: int


class ToolProgress(Struct, frozen=True):
    """Phase 8 item 8 — a chunk of a running tool's output. Emitted by the
    tool_loop mid-execution via `Runtime.inject_event` from the tool
    body's worker thread. The envelope lands with `producer=null` (same
    shape as `InterruptRequested`; external injection, not producer
    emission). The client's tool card renders these chunks under the
    open row's output pane; on `eof=True` (or on the paired ToolResult)
    the pane seals.

    call_id + step pair the progress to the originating ToolCall.
    offset is a monotonic byte offset within this tool call's stream
    (starts at 0, grows by len(chunk) per emit). eof marks the last
    chunk; on any tool that does not stream, no ToolProgress ever
    lands and the ToolResult carries the full output as today."""

    call_id: str
    tool: str
    step: int
    chunk: str
    offset: int
    eof: bool = False


# Event kinds this topology writes through `Runtime.inject_event` without registering a schema
# or a subscription for them. The registration cannot see them, so they are declared here: a
# reader that derives the record's vocabulary from the registration
# (scripts/gen_kinds.py, Sprint 096) adds these.
INJECTED_EVENT_KINDS: tuple[type[Struct], ...] = (ToolProgress,)


# Kind-name constants for the three tool-loop Structs. Inlined here when substrate.app was
# removed (r4:600-606); app.py used to derive these as `<Class>.__name__`.
FINAL_ANSWER: str = FinalAnswer.__name__
TOOL_CALL: str = ToolCall.__name__
TOOL_RESULT: str = ToolResult.__name__
