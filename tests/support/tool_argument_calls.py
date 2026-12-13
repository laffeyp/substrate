# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import json
from typing import Any

from substrate.agents.testing.tool_arguments import outcome, run_decoded
from substrate.agents.tools.tool import Tool
from substrate.agents.tools.tool_arguments import parse_tool_call


def recorded_arguments(name: str, named: dict[str, Any], suite: dict[str, Tool]) -> list[Any]:
    kind, (called, arguments) = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == name
    return list(arguments)


def decoded_outcome(tool: Tool, arguments: list[Any]) -> tuple[str, Any]:
    kind, text = outcome(lambda a: run_decoded(tool, a), list(arguments))
    return (kind, json.loads(text)) if kind == "ok" else (kind, text)
