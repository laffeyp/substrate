# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the helpers that check a tool's arguments, on the calculator and on a tool that errs."""

import json

import pytest
from msgspec import Struct

from substrate_testing.tool_arguments import (
    assert_schema_matches_literal,
    at_root,
    cancel_ctx,
    mask_root,
    observe,
    outcome,
    positional,
    run_decoded,
)
from substrate_tools.calculator import CALCULATOR, Add
from substrate_tools.tool import Tool
from substrate_tools.tool_arguments import arguments_schema


class Names(Struct, frozen=True):
    names: list[str]


def _suite(run):
    return {"probe": Tool("probe", "probe(names)", False, run, args_type=Names)}


def _golden(folder, schema):
    fixture = folder / "schemas.json"
    fixture.write_text(json.dumps({"add": schema}), encoding="utf-8")
    return fixture


def test_the_root_is_put_into_a_value_and_taken_out_of_it(tmp_path):
    recorded = {"<root>/a": ["<root>", ("<root>/b", 3, None)]}

    placed = at_root(recorded, tmp_path)

    assert placed == {f"{tmp_path}/a": [str(tmp_path), (f"{tmp_path}/b", 3, None)]}
    assert mask_root(placed, tmp_path) == recorded


def test_arguments_by_place_make_the_struct_of_the_tool():
    assert positional(Add, [2, 3]) == Add(2, 3)


def test_a_decoded_call_gives_the_answer_of_the_tool():
    assert run_decoded(CALCULATOR["add"], [2, 3]) == 5


def test_an_outcome_is_the_answer_or_the_error():
    assert outcome(lambda number: number + 1, 2) == ("ok", "3")
    assert outcome(int, "x")[0] == "ValueError"


def test_an_observed_call_gives_its_arguments_and_its_answer():
    assert observe(CALCULATOR, "add", {"a": 2, "b": 3}) == ([2, 3], ("ok", 5))


def test_an_observed_call_with_an_unknown_argument_is_refused_before_it_runs():
    (refusal,), result = observe(CALCULATOR, "add", {"a": 2, "c": 3})

    assert list(refusal.values()) == ["add: unknown argument(s) ['c']; it takes a, b"]
    assert result is None


def test_a_context_reaches_the_tool():
    suite = _suite(lambda arguments, context: context.call_id)

    assert observe(suite, "probe", {"names": []}, cancel_ctx([])) == ([[]], ("ok", "c0"))


def test_a_tool_that_changes_its_arguments_is_caught():
    suite = _suite(lambda arguments: arguments.names.append("late"))

    with pytest.raises(AssertionError, match="the arguments of probe after its run"):
        observe(suite, "probe", {"names": ["early"]})


def test_a_schema_that_is_the_recorded_one_passes(tmp_path):
    assert_schema_matches_literal(_golden(tmp_path, arguments_schema(Add)), CALCULATOR, "add")


def test_a_schema_that_differs_is_shown_beside_the_recorded_one(tmp_path):
    fixture = _golden(tmp_path, {"type": "object", "properties": {}})

    with pytest.raises(AssertionError, match=r"the schema of add: found \{.*\}, expected \{"):
        assert_schema_matches_literal(fixture, CALCULATOR, "add")


def test_a_tool_without_a_struct_is_named(tmp_path):
    suite = {"bare": Tool("bare", "bare()", False, lambda arguments, context: arguments)}

    with pytest.raises(AssertionError, match="bare takes no Struct"):
        observe(suite, "bare", {})
