# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import json
from typing import Any, Final

import msgspec
from msgspec import Struct

from substrate.agents.tools.tool import Tool

# A tool-call argument list whose only element is {ARGUMENT_ERROR_KEY: message} means the model's
# named arguments could not be mapped; the tool runner reports the message as ok=False.
ARGUMENT_ERROR_KEY: Final[str] = "__arg_error__"


def describe_suite(suite: dict[str, Tool]) -> str:
    """One line per tool — the available-tool surface to hand a model in its prompt."""
    return "\n".join(f"  {t.describe}" for t in suite.values())


# ── native tool-calling: per-tool JSON schemas + a robust dual-path parser ────────────────────────
# Per-tool input schemas (canonical function-tool `parameters`), derived from each tool's `args_type`
# by `arguments_schema`. PROPERTY ORDER IS THE ARG ORDER: a model tool-call arrives as a NAMED dict, and
# `named_to_positional` maps it back to the positional `run(args)` list in this order. Required
# params are always the leading, contiguous ones. A tool authored outside the library's tools
# (delegate, the substrate tools) carries its schema on the Tool itself.
def arguments_schema(args_type: type[Struct]) -> dict[str, Any]:
    """The model-facing parameter schema of an args Struct: `msgspec.json.schema` dereferenced to the
    one object schema, with the `title`, class-docstring `description`, an empty `required` and
    per-property `default` keys dropped (the model is shown `{type, properties, required}`, the
    shape the schema literal carried before the args Structs replaced it)."""
    root = msgspec.json.schema(args_type)
    schema = dict(root["$defs"][root["$ref"].rsplit("/", 1)[-1]])
    schema.pop("title", None)
    schema.pop("description", None)  # the Struct docstring is for readers of the code
    if not schema.get("required"):
        schema.pop("required", None)  # a Struct with no required field (bash_tasks): no empty list
    schema["properties"] = {
        k: {pk: pv for pk, pv in v.items() if pk not in ("title", "default")}
        for k, v in schema.get("properties", {}).items()
    }
    return schema


def decode_arguments(tool: Tool, args: list[Any]) -> Any:
    """The decode seam: the recorded positional args list -> the body's input. An unmigrated tool
    (`args_type` None) gets the list unchanged. A migrated tool gets its Struct, built by field order;
    a `None` element of an optional field is skipped so the field default applies (the
    `named_to_positional` gap-fill). The Struct is built WITHOUT validation: the body keeps the
    coercion helpers (`positive_integer`) that own the error text the model reads. A `x-args-passthrough`
    tool's single `[dict]` goes to `msgspec.convert`; the `[{ARGUMENT_ERROR_KEY: ...}]` sentinel stays a
    list (the loop reports it before any body runs)."""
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
    """The parameter schema for a tool: its `args_type`'s schema (a migrated, non-passthrough tool),
    else the tool's own `schema` field (a passthrough tool, or one authored outside the library).
    None if it has neither."""
    if (
        suite is not None
        and name in suite
        and suite[name].args_type is not None
        and not (suite[name].schema or {}).get(
            "x-args-passthrough"
        )  # a passthrough tool shows its own
    ):
        return arguments_schema(suite[name].args_type)  # type: ignore[arg-type]
    if suite is not None and name in suite:
        return suite[name].schema
    return None


def ollama_tools(suite: dict[str, Tool]) -> list[dict[str, Any]]:
    """The suite as Ollama `/api/chat` function tools — name + one-line description + JSON schema. A tool
    with no schema (no `args_type` and no `schema` on the Tool) is skipped — it cannot be presented for
    native tool-calling — rather than silently dropped with no trace."""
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
    """Parse the FIRST balanced JSON object out of a string; None if there isn't one. Scans from the
    first `{` to its matching `}` (brace depth, respecting string literals + escapes) rather than
    grabbing first-`{`-to-last-`}`. That old greedy span broke on a real qwen behavior the arena
    surfaced: a model that BATCHES several tool calls into one message emits `{..}\\n{..}\\n{..}`, whose
    outer span is invalid JSON -> the call degraded to a no-op FinalAnswer and zero tools ran. Taking
    the first balanced object turns that into the first tool call; the loop runs it and the model
    continues sequentially (KIT_DIARY #28 — parse REAL model output, not the canned single-object shape)."""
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
    """The tool's required parameter names (schema order) — used to turn a model's under-specified
    call (too few args) into a CLEAR typed error the model can act on, instead of a raw IndexError
    from the tool body. Surfaced by a live llama3.2:1b run that re-called write_file with no args.
    Falls back to a caller-composed tool's own schema.

    Sprint 052 fix: a schema carrying `x-args-passthrough: true` produces a positional args list
    of exactly ONE element (the whole named-args dict) via `named_to_positional`. Its `required`
    field is per-JSON-schema-property, not per-positional-arg — walking it directly here would
    check the length-1 args list against a length-N required list and fail the model's call every
    time (surfaced live: run_topology + run_topology_poll both required ≥1 named field, so the
    check tripped even when the call was well-formed). For passthrough schemas, required = 1
    (the passthrough dict); the impl validates the DICT keys itself."""
    schema = schema_for(name, suite) or {}
    if schema.get("x-args-passthrough"):
        return ["<args>"] if schema.get("required") else []
    return list(schema.get("required", []))


def named_to_positional(
    name: str, args: dict[str, Any], suite: dict[str, Tool] | None = None
) -> list[Any]:
    """Map a model's NAMED tool args back to the positional list `Tool.run` expects, in schema order.
     Stops at the first missing param so a later arg can never mis-align onto an earlier slot (required
     params are contiguous leading ones, so a trailing optional the model omitted just isn't passed).
     Falls back to a caller-composed tool's own schema.

     A tool whose schema carries `"x-args-passthrough": true` bypasses the iteration and receives
     the full named-args dict as a single positional element: `[args]`. This is the delegate seam
    : delegate's five optional kwargs (`model`, `child_session_name`, `context`,
     `baseline`, `timeout_seconds`) don't survive the "stop at first missing" contract — a model
     that skipped `model` but sent `timeout_seconds` would lose the trailing arg. The passthrough
     marker keeps every arg the model set."""
    schema = schema_for(name, suite) or {}
    if schema.get("x-args-passthrough"):
        return [dict(args)]
    props = list(schema.get("properties", {}))
    # arguments the mapping cannot place are reported, not dropped. A real model
    # called grep(pattern=...) because a prompt described `pattern`; the schema names `regex`,
    # the old loop dropped the unknown key, and the tool saw [] three times in a row.
    unknown = sorted(k for k in args if k not in props)
    if props and unknown:
        return [
            {
                ARGUMENT_ERROR_KEY: f"{name}: unknown argument(s) {unknown}; it takes {', '.join(props)}"
            }
        ]
    # A later argument given without an earlier optional one keeps its place: the gap is None,
    # which every tool reads as "use the default" (the old loop stopped at the gap and silently
    # dropped e.g. read_file's `limit` when `offset` was omitted).
    last = max((i for i, p in enumerate(props) if p in args), default=-1)
    return [args.get(p) for p in props[: last + 1]]


def parse_tool_call(message: dict[str, Any], suite: dict[str, Tool]) -> tuple[str, Any]:
    """Turn one Ollama chat message into the loop's next action, ROBUST across models (verified
    against real output: llama3.2 returns native `tool_calls`; qwen2.5-coder puts the same call as a
    JSON object in `content`). Native `tool_calls` first, then a JSON-in-content fallback; anything
    else is a final answer. Returns ("tool", (name, positional_args)) or ("answer", text)."""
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
