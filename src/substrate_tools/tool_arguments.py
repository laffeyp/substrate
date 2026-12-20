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
    return "\n".join(f"  {t.describe}" for t in suite.values())


def arguments_schema(args_type: type[Struct]) -> dict[str, Any]:
    root = msgspec.json.schema(args_type)
    schema = dict(root["$defs"][root["$ref"].rsplit("/", 1)[-1]])
    schema.pop("title", None)
    schema.pop("description", None)
    if not schema.get("required"):
        schema.pop("required", None)
    schema["properties"] = {
        k: {pk: pv for pk, pv in v.items() if pk not in ("title", "default")}
        for k, v in schema.get("properties", {}).items()
    }
    return schema


def decode_arguments(tool: Tool, args: list[Any]) -> Any:
    args_type = tool.args_type
    if args_type is None:
        return args
    if len(args) == 1 and isinstance(args[0], dict):
        if ARGUMENT_ERROR_KEY in args[0]:
            return args
        if tool.schema is not None and tool.schema.get("x-args-passthrough"):
            return msgspec.convert(args[0], args_type)
    fields: tuple[str, ...] = args_type.__struct_fields__
    required = len(fields) - len(args_type.__struct_defaults__)
    kwargs = {
        f: v
        for i, (f, v) in enumerate(zip(fields, args, strict=False))
        if v is not None or i < required
    }
    return args_type(**kwargs)


def schema_for(name: str, suite: dict[str, Tool] | None = None) -> dict[str, Any] | None:
    if (
        suite is not None
        and name in suite
        and suite[name].args_type is not None
        and not (suite[name].schema or {}).get("x-args-passthrough")
    ):
        return arguments_schema(suite[name].args_type)  # type: ignore[arg-type]
    if suite is not None and name in suite:
        return suite[name].schema
    return None


def ollama_tools(suite: dict[str, Tool]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for t in suite.values():
        params = schema_for(t.name, suite)
        if params is None:
            continue
        out.append(
            {
                "type": "function",
                "function": {"name": t.name, "description": t.describe, "parameters": params},
            }
        )
    return out


def _loads_obj(s: Any) -> Any:
    if not isinstance(s, str):
        return None
    start = s.find("{")
    if start == -1:
        return None
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(s)):
        c = s[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(s[start : i + 1])
                except (ValueError, TypeError):
                    return None
    return None


def required_parameters(name: str, suite: dict[str, Tool] | None = None) -> list[str]:
    schema = schema_for(name, suite) or {}
    if schema.get("x-args-passthrough"):
        return ["<args>"] if schema.get("required") else []
    return list(schema.get("required", []))


def named_to_positional(
    name: str, args: dict[str, Any], suite: dict[str, Tool] | None = None
) -> list[Any]:
    schema = schema_for(name, suite) or {}
    if schema.get("x-args-passthrough"):
        return [dict(args)]
    props = list(schema.get("properties", {}))
    unknown = sorted(k for k in args if k not in props)
    if props and unknown:
        message = f"{name}: unknown argument(s) {unknown}; it takes {', '.join(props)}"
        return [{ARGUMENT_ERROR_KEY: message}]
    last = max((i for i, p in enumerate(props) if p in args), default=-1)
    return [args.get(p) for p in props[: last + 1]]


def parse_tool_call(message: dict[str, Any], suite: dict[str, Tool]) -> tuple[str, Any]:
    for call in message.get("tool_calls") or []:
        fn = call.get("function", {})
        name = str(fn.get("name", ""))
        raw = fn.get("arguments", {})
        args = raw if isinstance(raw, dict) else _loads_obj(raw)
        if name in suite and isinstance(args, dict):
            return "tool", (name, named_to_positional(name, args, suite))
    content = str(message.get("content", "")).strip()
    obj = _loads_obj(content)
    if (
        isinstance(obj, dict)
        and str(obj.get("name", "")) in suite
        and isinstance(obj.get("arguments"), dict)
    ):
        return "tool", (
            str(obj["name"]),
            named_to_positional(str(obj["name"]), obj["arguments"], suite),
        )
    return "answer", content
