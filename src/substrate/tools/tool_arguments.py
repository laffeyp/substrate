# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_tools.tool_arguments`."""

from substrate_tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    describe_suite,
    named_to_positional,
    ollama_tools,
    parse_tool_call,
    required_parameters,
    schema_for,
)

__all__ = [
    "ARGUMENT_ERROR_KEY",
    "arguments_schema",
    "decode_arguments",
    "describe_suite",
    "named_to_positional",
    "ollama_tools",
    "parse_tool_call",
    "required_parameters",
    "schema_for",
]
