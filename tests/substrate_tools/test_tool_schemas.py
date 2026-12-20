# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a model is shown the recorded schema of each tool, and what it must give."""

from __future__ import annotations

import json
from pathlib import Path

import msgspec
import pytest

from substrate.testing_support.tool_arguments import golden_tool_schema
from substrate_tools import tool_arguments
from substrate_tools.tool import Tool
from substrate_tools.tool_arguments import (
    arguments_schema,
    named_to_positional,
    ollama_tools,
    parse_tool_call,
    required_parameters,
    schema_for,
)
from tests.support.tool_argument_suite import every_tool
from tests.support.tool_schemas import GOLDEN_SCHEMAS

_GOLDEN = json.loads(GOLDEN_SCHEMAS.read_text())
_SUITE = every_tool(Path("."))


def test_no_schema_is_written_out_in_the_module() -> None:
    assert not [name for name in dir(tool_arguments) if name.endswith("_SCHEMAS")]


def test_the_library_holds_the_recorded_tools_in_their_order() -> None:
    assert list(_SUITE) == list(_GOLDEN)


@pytest.mark.parametrize("name", _GOLDEN)
def test_a_tools_schema_is_the_recorded_one_byte_for_byte(name: str) -> None:
    args_type = _SUITE[name].args_type
    assert args_type is not None
    golden = msgspec.json.encode(golden_tool_schema(GOLDEN_SCHEMAS, name))

    assert msgspec.json.encode(schema_for(name, _SUITE)) == golden
    assert msgspec.json.encode(arguments_schema(args_type)) == golden


def test_a_model_is_shown_every_tool_with_its_recorded_schema() -> None:
    shown = [tool["function"] for tool in ollama_tools(_SUITE)]

    assert [tool["name"] for tool in shown] == list(_GOLDEN)
    assert [msgspec.json.encode(tool["parameters"]) for tool in shown] == [
        msgspec.json.encode(schema) for schema in _GOLDEN.values()
    ]


@pytest.mark.parametrize("name", _GOLDEN)
def test_the_required_arguments_are_those_of_the_recorded_schema(name: str) -> None:
    assert required_parameters(name, _SUITE) == _GOLDEN[name].get("required", [])


def test_named_arguments_are_recorded_by_place_with_null_for_a_gap() -> None:
    function = {"name": "read_file", "arguments": {"path": "a", "limit": 3}}

    found = parse_tool_call({"tool_calls": [{"function": function}]}, _SUITE)

    assert found == ("tool", ("read_file", ["a", None, 3]))


def test_a_tool_without_args_type_shows_its_own_schema_and_none_without_one() -> None:
    own = {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}
    suite = {
        "outside": Tool("outside", "o", True, lambda args, ctx=None: args, schema=own),
        "bare": Tool("bare", "b", True, lambda args, ctx=None: args),
    }

    assert schema_for("outside", suite) == own
    assert schema_for("bare", suite) is None
    assert schema_for("read_file", suite) is None
    assert [tool["function"]["name"] for tool in ollama_tools(suite)] == ["outside"]


def test_a_tool_that_takes_names_shows_its_own_schema_and_is_given_the_names() -> None:
    class Options(msgspec.Struct, frozen=True):
        model: str = "m"

    schema = {
        "type": "object",
        "properties": {"model": {"type": "string"}},
        "x-args-passthrough": True,
    }
    tool = Tool("p", "p", True, lambda args, ctx=None: args, schema=schema, args_type=Options)

    assert schema_for("p", {"p": tool}) is schema
    assert named_to_positional("p", {"model": "z"}, {"p": tool}) == [{"model": "z"}]
