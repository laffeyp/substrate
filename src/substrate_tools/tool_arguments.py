# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Turns a model's tool call into a tool's arguments, and builds the schemas a model is shown."""

from __future__ import annotations

import json
from typing import Any, Final

import msgspec
from msgspec import Struct

from substrate_tools.tool import Tool

ARGUMENT_ERROR_KEY: Final[str] = "__arg_error__"


def describe_suite(suite: dict[str, Tool]) -> str:
    return "\n".join(f"  {tool.describe}" for tool in suite.values())


def arguments_schema(args_type: type[Struct]) -> dict[str, Any]:
    root = msgspec.json.schema(args_type)
    schema = dict(root["$defs"][root["$ref"].rsplit("/", 1)[-1]])
    schema.pop("title", None)
    schema.pop("description", None)
    if not schema.get("required"):
        schema.pop("required", None)
    schema["properties"] = {
        name: {key: value for key, value in field.items() if key not in ("title", "default")}
        for name, field in schema.get("properties", {}).items()
    }
    return schema


def _takes_names(schema: dict[str, Any] | None) -> bool:
    return bool((schema or {}).get("x-args-passthrough"))


def decode_arguments(tool: Tool, args: list[Any]) -> Struct | list[Any]:
    args_type = tool.args_type
    if args_type is None:
        return args
    if len(args) == 1 and isinstance(args[0], dict):
        if ARGUMENT_ERROR_KEY in args[0]:
            return args
        if _takes_names(tool.schema):
            return msgspec.convert(args[0], args_type)
    fields = args_type.__struct_fields__
    required = len(fields) - len(args_type.__struct_defaults__)
    given = zip(fields, args, strict=False)
    return args_type(
        **{
            name: value
            for place, (name, value) in enumerate(given)
            if value is not None or place < required
        }
    )


def schema_for(name: str, suite: dict[str, Tool] | None = None) -> dict[str, Any] | None:
    tool = (suite or {}).get(name)
    if tool is None:
        return None
    if tool.args_type is None or _takes_names(tool.schema):
        return tool.schema
    return arguments_schema(tool.args_type)


def ollama_tools(suite: dict[str, Tool]) -> list[dict[str, Any]]:
    described = ((tool, schema_for(tool.name, suite)) for tool in suite.values())
    return [
        {
            "type": "function",
            "function": {"name": tool.name, "description": tool.describe, "parameters": schema},
        }
        for tool, schema in described
        if schema is not None
    ]


def _first_object(text: str) -> dict[str, Any] | None:
    start = text.find("{")
    if start == -1:
        return None
    try:
        found: dict[str, Any] = json.JSONDecoder().raw_decode(text, start)[0]
    except ValueError:
        return None
    return found


def required_parameters(name: str, suite: dict[str, Tool] | None = None) -> list[str]:
    schema = schema_for(name, suite) or {}
    if _takes_names(schema):
        return ["<args>"] if schema.get("required") else []
    return list(schema.get("required", []))


def named_to_positional(
    name: str, args: dict[str, Any], suite: dict[str, Tool] | None = None
) -> list[Any]:
    schema = schema_for(name, suite) or {}
    if _takes_names(schema):
        return [dict(args)]
    parameters = list(schema.get("properties", {}))
    unknown = sorted(given for given in args if given not in parameters)
    if parameters and unknown:
        message = f"{name}: unknown argument(s) {unknown}; it takes {', '.join(parameters)}"
        return [{ARGUMENT_ERROR_KEY: message}]
    last = max((i for i, parameter in enumerate(parameters) if parameter in args), default=-1)
    return [args.get(parameter) for parameter in parameters[: last + 1]]


def parse_tool_call(message: dict[str, Any], suite: dict[str, Tool]) -> tuple[str, Any]:
    for call in message.get("tool_calls") or []:
        function = call.get("function", {})
        name = str(function.get("name", ""))
        args = function.get("arguments", {})
        if isinstance(args, str):
            args = _first_object(args)
        if name in suite and isinstance(args, dict):
            return "tool", (name, named_to_positional(name, args, suite))
    content = str(message.get("content", "")).strip()
    written = _first_object(content) or {}
    name, args = str(written.get("name", "")), written.get("arguments")
    if name in suite and isinstance(args, dict):
        return "tool", (name, named_to_positional(name, args, suite))
    return "answer", content
