# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Byte-comparison proof for a tool migrated to a typed args Struct (sprints 431, 432).

A migrated tool's recorded `ToolCall.args` stays the positional list and its `ToolResult` payload
stays the same bytes. `assert_tool_bytes_identical` runs each model named-dict input through
`parse_tool_call`, then compares, between a verbatim copy of the pre-seam list body and
`tool.run(decode_args(tool, args))`, the encoded result or the exception type and text.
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

from substrate.topologies.tool_loop.tools import (
    ARG_ERROR_KEY,
    Tool,
    ToolContext,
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


# one input: (label, the model's named arguments, the recorded positional list or None to skip that check)
Case = tuple[str, dict[str, Any], list[Any] | None]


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


def assert_tool_bytes_identical(
    suite: dict[str, Tool],
    name: str,
    old_body: Callable[[list[Any]], Any],
    cases: Sequence[Case],
    ctx: ToolContext | None = None,
) -> None:
    """For each case: the recorded args list (and, when given, its expected value) and the body
    outcome of `old_body(list)` equal `tool.run(decode_args(tool, list))`. A `[{ARG_ERROR_KEY}]`
    sentinel never reaches a body, so it is checked as the loop sees it: left a list by the decode.
    `ctx` is the context the body is passed (None: outside a call)."""
    tool = suite[name]
    assert tool.args_type is not None, f"{name} is not migrated"
    for label, named, expected_args in cases:
        kind, (called, args) = parse_tool_call(
            {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
        )
        assert kind == "tool" and called == name, label
        if expected_args is not None:
            assert args == expected_args, (
                label
            )  # the recorded list is the positional list, unchanged
        recorded = msgspec.json.encode(args)
        if len(args) == 1 and isinstance(args[0], dict) and ARG_ERROR_KEY in args[0]:
            assert decode_args(tool, list(args)) == args, label
            continue
        old = outcome(old_body, list(args))
        new = outcome(
            lambda a: (
                tool.run(decode_args(tool, a))
                if ctx is None
                else tool.run(decode_args(tool, a), ctx)
            ),
            list(args),
        )
        assert new == old, (label, old, new)
        assert msgspec.json.encode(args) == recorded, label  # decode did not mutate the record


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
