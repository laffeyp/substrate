# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The calculator's two tools, add and mul, that scripted sessions and tests run."""

from __future__ import annotations

from typing import Final

from msgspec import Struct

from substrate.agents.tools.tool import Tool, ToolContext

TOOL_NAME_ADD: Final[str] = "add"
TOOL_NAME_MUL: Final[str] = "mul"


class Add(Struct, frozen=True):
    a: float
    b: float


class Mul(Struct, frozen=True):
    a: float
    b: float


def _add(arguments: Add, context: ToolContext | None = None) -> int:
    return int(arguments.a) + int(arguments.b)


def _mul(arguments: Mul, context: ToolContext | None = None) -> int:
    return int(arguments.a) * int(arguments.b)


CALCULATOR: dict[str, Tool] = {
    "add": Tool(TOOL_NAME_ADD, "add(a, b) -> a+b", True, _add, args_type=Add),
    "mul": Tool(TOOL_NAME_MUL, "mul(a, b) -> a*b", True, _mul, args_type=Mul),
}
