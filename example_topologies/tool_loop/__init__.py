# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop: a model calls tools until it gives a final answer, and the events it records."""

from .events import (
    FINAL_ANSWER,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolProgress,
    ToolResult,
)
from .model_step import ModelStep, answer_text, step_input, stopped_answer, trailing_failures
from .script import add_then_multiply, listed, scripted_step
from .topology import ToolLoop

__all__ = [
    "FINAL_ANSWER",
    "TOOL_CALL",
    "TOOL_RESULT",
    "FinalAnswer",
    "ModelStep",
    "ToolCall",
    "ToolLoop",
    "ToolProgress",
    "ToolResult",
    "add_then_multiply",
    "answer_text",
    "listed",
    "scripted_step",
    "step_input",
    "stopped_answer",
    "trailing_failures",
]
