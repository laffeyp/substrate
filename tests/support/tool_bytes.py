# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Doubles for a tool migrated to a typed args Struct (sprints 431-437).

`observe` runs a model named-dict input through `parse_tool_call` and
`tool.run(decode_arguments(tool, args))` and returns the recorded list and the result
or the exception type and text, for a test to compare with a pinned literal.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import msgspec

from substrate.agents.testing.tool_arguments import outcome
from substrate.agents.tools.tool import Tool, ToolContext
from substrate.agents.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    decode_arguments,
    parse_tool_call,
)

GOLDEN_SCHEMAS = Path(__file__).resolve().parent.parent / "fixtures" / "tool_schemas_437.json"


def at_root(value: Any, root: Path) -> Any:
    """`value` with every `<root>` in a string replaced by `root`, through lists, tuples and
    dicts."""
    if isinstance(value, str):
        return value.replace("<root>", str(root))
    if isinstance(value, list):
        return [at_root(v, root) for v in value]
    if isinstance(value, tuple):
        return tuple(at_root(v, root) for v in value)
    if isinstance(value, dict):
        return {at_root(k, root): at_root(v, root) for k, v in value.items()}
    return value


def mask_root(value: Any, root: Path) -> Any:
    """`value` with `root` (and its resolved form) in a string replaced by `<root>`, through lists,
    tuples and dicts."""
    if isinstance(value, str):
        return value.replace(str(root.resolve()), "<root>").replace(str(root), "<root>")
    if isinstance(value, list):
        return [mask_root(v, root) for v in value]
    if isinstance(value, tuple):
        return tuple(mask_root(v, root) for v in value)
    if isinstance(value, dict):
        return {mask_root(k, root): mask_root(v, root) for k, v in value.items()}
    return value


def observe(
    suite: dict[str, Tool], name: str, named: dict[str, Any], ctx: ToolContext | None = None
) -> tuple[list[Any], tuple[str, Any] | None]:
    """What the loop does for one model call: `parse_tool_call` records the positional list, then
    `tool.run(decode_arguments(tool, args), ctx)` gives the result.
    Returns the recorded list and either
    `("ok", the result as the ToolResult payload decodes)` or `(exception type name,
    str(exception))`. A `[{ARGUMENT_ERROR_KEY}]` sentinel never reaches a body: it is checked as
    left a list by the decode
    and returns `None` for the result."""
    tool = suite[name]
    assert tool.args_type is not None, f"{name} is not migrated"
    kind, (called, args) = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == name, name
    recorded = msgspec.json.encode(args)
    if len(args) == 1 and isinstance(args[0], dict) and ARGUMENT_ERROR_KEY in args[0]:
        assert decode_arguments(tool, list(args)) == args, name
        return list(args), None
    kind_, text = outcome(
        lambda a: (
            tool.run(decode_arguments(tool, a))
            if ctx is None
            else tool.run(decode_arguments(tool, a), ctx)
        ),
        list(args),
    )
    assert msgspec.json.encode(args) == recorded, name
    return list(args), ((kind_, json.loads(text)) if kind_ == "ok" else (kind_, text))
