# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exports the `Tool` type, the suite and inspect builders, the task table and argument helpers."""

from substrate.tools.background_tasks import Task, TaskStatus, TaskTable
from substrate.tools.calculator import CALCULATOR
from substrate.tools.exceptions import ToolCancelled, ToolCancelledError
from substrate.tools.record_tools import make_inspect_record
from substrate.tools.shell_tool import kill_process_group
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import (
    TOOL_NAME_BASH,
    TOOL_NAME_BASH_OUTPUT,
    TOOL_NAME_BASH_STOP,
    TOOL_NAME_BASH_TASKS,
    TOOL_NAME_EDIT_FILE,
    TOOL_NAME_READ_FILE,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
)
from substrate.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    describe_suite,
    named_to_positional,
    ollama_tools,
    parse_tool_call,
    required_parameters,
)
from substrate.tools.utils import positive_integer, require_argument, resolve_path

__all__ = [
    "ARGUMENT_ERROR_KEY",
    "CALCULATOR",
    "TOOL_NAME_BASH",
    "TOOL_NAME_BASH_OUTPUT",
    "TOOL_NAME_BASH_STOP",
    "TOOL_NAME_BASH_TASKS",
    "TOOL_NAME_EDIT_FILE",
    "TOOL_NAME_READ_FILE",
    "TOOL_NAME_WRITE_FILE",
    "Task",
    "TaskStatus",
    "TaskTable",
    "Tool",
    "ToolCancelled",
    "ToolCancelledError",
    "ToolContext",
    "arguments_schema",
    "decode_arguments",
    "describe_suite",
    "file_and_shell_suite",
    "kill_process_group",
    "make_inspect_record",
    "named_to_positional",
    "ollama_tools",
    "parse_tool_call",
    "positive_integer",
    "require_argument",
    "required_parameters",
    "resolve_path",
]
