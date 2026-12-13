# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Doubles for a tool migrated to a typed args Struct (sprints 431-437).

A migrated tool's recorded `ToolCall.args` stays the positional list.
`assert_schema_matches_literal` pins `arguments_schema(tool.args_type)` to the tool's entry in the
schema fixture it is given (`tests/fixtures/tool_schemas_437.json`), the schema literal as it
stood before sprint 437 removed it.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import msgspec
from msgspec import Struct

from substrate.agents.tools.tool import Tool, ToolContext
from substrate.agents.tools.tool_arguments import arguments_schema, decode_arguments, ollama_tools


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
