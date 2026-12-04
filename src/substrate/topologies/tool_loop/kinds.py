"""The tool loop's closed enum of who asked for a tool call (a kind is its event struct's class name)."""

from __future__ import annotations

from enum import StrEnum


class ToolCallOrigin(StrEnum):
    """ToolCall.origin and ToolResult.origin (session vocabulary § Q.6, K286): who asked for the
    call. Either way Substrate's tool producer runs it and writes its ToolResult."""

    REPLY = "reply"  # the model step's reply asked for it; the next model step reads the result
    MCP = "mcp"  # a harness driver called it over MCP; the result goes back over MCP
