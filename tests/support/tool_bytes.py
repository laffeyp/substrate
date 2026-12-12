# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Doubles for a tool migrated to a typed args Struct (sprints 431-437).

A migrated tool's recorded `ToolCall.args` stays the positional list. `observe` runs a model named-dict
input through `parse_tool_call` and `tool.run(decode_args(tool, args))` and returns the recorded list and
the result or the exception type and text, for a test to compare with a pinned literal.
`assert_schema_matches_literal` pins `args_schema(tool.args_type)` to the tool's entry in
`tests/fixtures/tool_schemas_437.json`, the schema literal as it stood before sprint 437 removed it.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import msgspec
from msgspec import Struct

from substrate.agents.tools.tool import Tool, ToolContext
from substrate.agents.tools.tool_arguments import (
    ARG_ERROR_KEY,
    args_schema,
    decode_args,
    ollama_tools,
    parse_tool_call,
)

_GOLDEN_SCHEMAS = Path(__file__).resolve().parent.parent / "fixtures" / "tool_schemas_437.json"


def golden_tool_schema(name: str) -> dict[str, Any]:
    """The model-facing schema of a built-in tool as the module-level schema literal held it at sprint 436."""
    schemas: dict[str, dict[str, Any]] = json.loads(_GOLDEN_SCHEMAS.read_text())
    return schemas[name]


def positional(args_type: type[Struct], args: Sequence[Any]) -> Any:
    """The body input a migrated tool receives for a recorded positional list: `decode_args` by field
    order, a `None` element of a defaulted field skipped. For a test that calls a body directly."""
    stub = Tool(args_type.__name__, "", False, lambda a, ctx=None: a, args_type=args_type)
    return decode_args(stub, list(args))


def run_decoded(tool: Tool, args: list[Any], ctx: ToolContext | None = None) -> Any:
    """What the loop does for one call: `tool.run(decode_args(tool, args), ctx)`. For a test that calls a
    migrated tool's body with the recorded positional list."""
    return tool.run(decode_args(tool, args), ctx)


def cancel_ctx(hooks: list[Callable[[], None]]) -> ToolContext:
    """A `ToolContext` whose `on_cancel` appends to `hooks`, the list the producer runs when a call
    is cancelled; progress is dropped. For a test that drives the cancel path without a producer."""

    def _drop(chunk: str, *, offset: int, eof: bool) -> None:
        return None

    return ToolContext(
        runtime=None,
        record_root=None,
        call_id="c0",
        report_progress=_drop,
        on_cancel=hooks.append,
    )


def outcome(fn: Callable[[Any], Any], args: Any) -> tuple[str, str]:
    """What the loop would record for one body call: the encoded result, or the exception's type and
    text (the loop records `str(e)`)."""
    try:
        return "ok", msgspec.json.encode(fn(args)).decode()
    except Exception as e:  # noqa: BLE001 - the loop records str(e); compare the type and text
        return type(e).__name__, str(e)


def at_root(value: Any, root: Path) -> Any:
    """`value` with every `<root>` in a string replaced by `root`, through lists, tuples and dicts."""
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
    `tool.run(decode_args(tool, args), ctx)` gives the result. Returns the recorded list and either
    `("ok", the result as the ToolResult payload decodes)` or `(exception type name, str(exception))`.
    A `[{ARG_ERROR_KEY}]` sentinel never reaches a body: it is checked as left a list by the decode
    and returns `None` for the result."""
    tool = suite[name]
    assert tool.args_type is not None, f"{name} is not migrated"
    kind, (called, args) = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == name, name
    recorded = msgspec.json.encode(args)
    if len(args) == 1 and isinstance(args[0], dict) and ARG_ERROR_KEY in args[0]:
        assert decode_args(tool, list(args)) == args, name
        return list(args), None
    kind_, text = outcome(
        lambda a: (
            tool.run(decode_args(tool, a)) if ctx is None else tool.run(decode_args(tool, a), ctx)
        ),
        list(args),
    )
    assert msgspec.json.encode(args) == recorded, name
    return list(args), ((kind_, json.loads(text)) if kind_ == "ok" else (kind_, text))


def assert_schema_matches_literal(suite: dict[str, Tool], name: str) -> None:
    """`args_schema(tool.args_type)` equals the pre-437 literal entry (the golden fixture), is dereferenced, and is what
    `ollama_tools` shows the model, byte for byte."""
    tool = suite[name]
    assert tool.args_type is not None, f"{name} is not migrated"
    derived = args_schema(tool.args_type)
    golden = golden_tool_schema(name)
    assert derived == golden, name
    assert list(derived["properties"]) == list(golden["properties"]), name
    flat = msgspec.json.encode(derived).decode()
    assert "$ref" not in flat and "$defs" not in flat and "title" not in flat, name
    shown = next(
        t["function"]["parameters"] for t in ollama_tools(suite) if t["function"]["name"] == name
    )
    assert msgspec.json.encode(shown) == msgspec.json.encode(golden), name
