# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop: a model calling tools until it gives a FinalAnswer, and the events it records."""

from .events import (
    FINAL_ANSWER,
    INJECTED_EVENT_KINDS,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolCallOrigin,
    ToolProgress,
    ToolResult,
)
from .model_step import (
    ModelStep,
    answer_text,
    step_input,
    stopped_answer,
    trailing_failures,
)
from .topology import tool_loop_topology

__all__ = [
    "FINAL_ANSWER",
    "INJECTED_EVENT_KINDS",
    "TOOL_CALL",
    "TOOL_RESULT",
    "FinalAnswer",
    "ModelStep",
    "ToolCall",
    "ToolCallOrigin",
    "ToolProgress",
    "ToolResult",
    "answer_text",
    "step_input",
    "stopped_answer",
    "tool_loop_topology",
    "trailing_failures",
]
