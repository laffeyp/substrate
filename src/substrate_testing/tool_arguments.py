# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers that check a tool's typed arguments: schema, decoding, recorded form and outcome."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, cast

import msgspec
from msgspec import Struct

from substrate_tools.tool import Tool, ToolContext
from substrate_tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    ollama_tools,
    parse_tool_call,
)


_ROOT = "<root>"


def _with_texts(value: object, replace: Callable[[str], str]) -> object:
    if isinstance(value, str):
        return replace(value)
    if isinstance(value, list):
        return [_with_texts(item, replace) for item in value]
    if isinstance(value, tuple):
        return tuple(_with_texts(item, replace) for item in value)
    if isinstance(value, dict):
        return {
            _with_texts(key, replace): _with_texts(item, replace) for key, item in value.items()
        }
    return value


def at_root[T](value: T, root: Path) -> T:
    return cast(T, _with_texts(value, lambda text: text.replace(_ROOT, str(root))))


def mask_root[T](value: T, root: Path) -> T:
    def masked(text: str) -> str:
        return text.replace(str(root.resolve()), _ROOT).replace(str(root), _ROOT)

    return cast(T, _with_texts(value, masked))


def golden_tool_schema(fixture: Path, name: str) -> dict[str, Any]:
    schemas: dict[str, dict[str, Any]] = json.loads(fixture.read_text(encoding="utf-8"))
    return schemas[name]


def positional[A: Struct](struct: type[A], given: Sequence[object]) -> A:
    stub = Tool(struct.__name__, "", False, lambda arguments, context: arguments, args_type=struct)
    return cast(A, decode_arguments(stub, list(given)))


def run_decoded(tool: Tool, given: list[Any], context: ToolContext | None = None) -> object:
    return tool.run(decode_arguments(tool, given), context)


def cancel_ctx(hooks: list[Callable[[], None]]) -> ToolContext:
    def report_to_nobody(chunk: str, *, offset: int, eof: bool) -> None:
        return None

    return ToolContext(
        runtime=None,
        record_root=None,
        call_id="c0",
        report_progress=report_to_nobody,
        on_cancel=hooks.append,
    )


def outcome[A](run: Callable[[A], object], given: A) -> tuple[str, str]:
    try:
        return "ok", msgspec.json.encode(run(given)).decode()
    except Exception as error:  # noqa: BLE001 - the loop records str(e); compare the type and text
        return type(error).__name__, str(error)


def _expect(found: object, expected: object, what: str) -> None:
    if found != expected:
        raise AssertionError(f"{what}: found {found!r}, expected {expected!r}")


def _struct_of(suite: dict[str, Tool], name: str) -> type[Struct]:
    struct = suite[name].args_type
    if struct is None:
        raise AssertionError(f"{name} takes no Struct")
    return struct


def assert_schema_matches_literal(fixture: Path, suite: dict[str, Tool], name: str) -> None:
    derived = arguments_schema(_struct_of(suite, name))
    golden = golden_tool_schema(fixture, name)
    _expect(derived, golden, f"the schema of {name}")
    _expect(list(derived["properties"]), list(golden["properties"]), f"the order of {name}")
    written = msgspec.json.encode(derived).decode()
    unwanted = [word for word in ("$ref", "$defs", "title") if word in written]
    _expect(unwanted, [], f"words that stay out of the schema of {name}")
    shown = {tool["function"]["name"]: tool["function"] for tool in ollama_tools(suite)}
    _expect(
        msgspec.json.encode(shown[name]["parameters"]),
        msgspec.json.encode(golden),
        f"the schema of {name} a model is shown",
    )


def observe(
    suite: dict[str, Tool], name: str, named: dict[str, Any], context: ToolContext | None = None
) -> tuple[list[Any], tuple[str, Any] | None]:
    _struct_of(suite, name)
    kind, call = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    _expect(kind, "tool", f"the answer to a call of {name}")
    called, given = call
    _expect(called, name, "the tool called")
    if _is_refused(given):
        _expect(decode_arguments(suite[name], list(given)), given, f"the refusal of {name}")
        return list(given), None
    recorded = msgspec.json.encode(given)
    result = _run(suite[name], given, context)
    _expect(msgspec.json.encode(given), recorded, f"the arguments of {name} after its run")
    return list(given), result


def _is_refused(given: list[Any]) -> bool:
    return len(given) == 1 and isinstance(given[0], dict) and ARGUMENT_ERROR_KEY in given[0]


def _run(tool: Tool, given: list[Any], context: ToolContext | None) -> tuple[str, Any]:
    run = cast(Callable[..., object], tool.run)
    contexts = () if context is None else (context,)
    kind, text = outcome(
        lambda arguments: run(decode_arguments(tool, arguments), *contexts), list(given)
    )
    return (kind, json.loads(text)) if kind == "ok" else (kind, text)
