# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 437: the module-level tool schema literal is gone; `schema_for` returns
`arguments_schema(args_type)` for a migrated non-passthrough tool and the Tool's own `schema`
otherwise. The model-facing schema of the 15 built-in tools is the byte sequence the literal
held at sprint 436 (tests/fixtures/tool_schemas_437.json, captured from HEAD before the
literal was deleted), through `schema_for`, `ollama_tools` and
`required_parameters`; the recorded positional list and the passthrough path are unchanged."""

from __future__ import annotations

import json
from pathlib import Path

import msgspec
from substrate.agents.testing.tool_arguments import golden_tool_schema
from tests.support.tool_bytes import GOLDEN_SCHEMAS

from substrate.agents.tools.tool import Tool
from substrate.agents.tools import tool_arguments as T
from substrate.agents.tools.tool_arguments import (
    arguments_schema,
    named_to_positional,
    ollama_tools,
    parse_tool_call,
    required_parameters,
    schema_for,
)
from examples.tool_loop.calculator import CALCULATOR
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS

_GOLDEN = json.loads(GOLDEN_SCHEMAS.read_text())


def _builtin_suite() -> dict[str, Tool]:
    return {
        **CALCULATOR,
        **file_and_shell_suite(
            Path("."),
            owner="test",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SUBSTRATE_LAUNCH_VARS,
        ),
    }


def test_the_schema_literal_is_gone() -> None:
    assert not [n for n in dir(T) if n.endswith("_SCHEMAS")]


def test_builtin_suite_is_exactly_the_golden_tools_in_order() -> None:
    assert list(_builtin_suite()) == list(_GOLDEN)


def test_schema_for_and_ollama_tools_are_byte_identical_to_the_pre_437_literal() -> None:
    suite = _builtin_suite()
    for name, tool in suite.items():
        assert tool.args_type is not None, name
        assert msgspec.json.encode(schema_for(name, suite)) == msgspec.json.encode(
            golden_tool_schema(GOLDEN_SCHEMAS, name)
        ), name
        assert msgspec.json.encode(arguments_schema(tool.args_type)) == msgspec.json.encode(
            golden_tool_schema(GOLDEN_SCHEMAS, name)
        ), name
    shown = ollama_tools(suite)
    assert [t["function"]["name"] for t in shown] == list(_GOLDEN)
    for t in shown:
        assert msgspec.json.encode(t["function"]["parameters"]) == msgspec.json.encode(
            _GOLDEN[t["function"]["name"]]
        )


def test_required_params_and_recorded_positional_list_are_unchanged() -> None:
    suite = _builtin_suite()
    for name in suite:
        assert required_parameters(name, suite) == _GOLDEN[name].get("required", []), name
    kind, (called, args) = parse_tool_call(
        {
            "tool_calls": [
                {"function": {"name": "read_file", "arguments": {"path": "a", "limit": 3}}}
            ]
        },
        suite,
    )
    assert (kind, called, args) == ("tool", "read_file", ["a", None, 3])


def test_a_tool_without_args_type_shows_its_own_schema_and_none_without_one() -> None:
    own = {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}
    suite = {
        "outside": Tool("outside", "o", True, lambda a, ctx=None: a, schema=own),
        "bare": Tool("bare", "b", True, lambda a, ctx=None: a),
    }
    assert schema_for("outside", suite) == own
    assert schema_for("bare", suite) is None
    assert schema_for("read_file", suite) is None  # no suite entry: no schema by name alone
    assert [t["function"]["name"] for t in ollama_tools(suite)] == ["outside"]


def test_passthrough_tool_shows_its_own_schema_not_the_struct_derived_one() -> None:
    class Opts(msgspec.Struct, frozen=True):
        model: str = "m"

    schema = {
        "type": "object",
        "properties": {"model": {"type": "string"}},
        "x-args-passthrough": True,
    }
    suite = {"p": Tool("p", "p", True, lambda a, ctx=None: a, schema=schema, args_type=Opts)}
    assert schema_for("p", suite) is schema
    assert named_to_positional("p", {"model": "z"}, suite) == [{"model": "z"}]
