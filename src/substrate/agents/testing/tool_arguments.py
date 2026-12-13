# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Doubles for a tool migrated to a typed args Struct (sprints 431-437).

A migrated tool's recorded `ToolCall.args` stays the positional list.
`assert_schema_matches_literal` pins `arguments_schema(tool.args_type)` to the tool's entry in the
schema fixture it is given (`tests/fixtures/tool_schemas_437.json`), the schema literal as it
stood before sprint 437 removed it. `observe` runs a model's named
arguments through `parse_tool_call` and the tool, and returns the recorded list with the result or
the exception type and text.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, cast

import msgspec
from msgspec import Struct

from substrate.agents.tools.tool import Tool, ToolContext
from substrate.agents.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    ollama_tools,
    parse_tool_call,
)


def at_root(value: Any, root: Path) -> Any:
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
    if isinstance(value, str):
        return value.replace(str(root.resolve()), "<root>").replace(str(root), "<root>")
    if isinstance(value, list):
        return [mask_root(v, root) for v in value]
    if isinstance(value, tuple):
        return tuple(mask_root(v, root) for v in value)
    if isinstance(value, dict):
        return {mask_root(k, root): mask_root(v, root) for k, v in value.items()}
    return value


def golden_tool_schema(fixture: Path, name: str) -> dict[str, Any]:
    schemas: dict[str, dict[str, Any]] = json.loads(fixture.read_text())
    return schemas[name]


def positional(args_type: type[Struct], args: Sequence[Any]) -> Any:
    stub = Tool(
        args_type.__name__, "", False, lambda arguments, context: arguments, args_type=args_type
    )
    return decode_arguments(stub, list(args))


def run_decoded(tool: Tool, args: list[Any], ctx: ToolContext | None = None) -> Any:
    return tool.run(decode_arguments(tool, args), ctx)


def cancel_ctx(hooks: list[Callable[[], None]]) -> ToolContext:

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
    try:
        return "ok", msgspec.json.encode(fn(args)).decode()
    except Exception as e:  # noqa: BLE001 - the loop records str(e); compare the type and text
        return type(e).__name__, str(e)


def assert_schema_matches_literal(fixture: Path, suite: dict[str, Tool], name: str) -> None:
    tool = suite[name]
    assert tool.args_type is not None, f"{name} is not migrated"
    derived = arguments_schema(tool.args_type)
    golden = golden_tool_schema(fixture, name)
    assert derived == golden, name
    assert list(derived["properties"]) == list(golden["properties"]), name
    flat = msgspec.json.encode(derived).decode()
    assert "$ref" not in flat and "$defs" not in flat and "title" not in flat, name
    shown = next(
        t["function"]["parameters"] for t in ollama_tools(suite) if t["function"]["name"] == name
    )
    assert msgspec.json.encode(shown) == msgspec.json.encode(golden), name


def observe(
    suite: dict[str, Tool], name: str, named: dict[str, Any], ctx: ToolContext | None = None
) -> tuple[list[Any], tuple[str, Any] | None]:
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
            cast(Callable[[Any], Any], tool.run)(decode_arguments(tool, a))
            if ctx is None
            else tool.run(decode_arguments(tool, a), ctx)
        ),
        list(args),
    )
    assert msgspec.json.encode(args) == recorded, name
    return list(args), ((kind_, json.loads(text)) if kind_ == "ok" else (kind_, text))
