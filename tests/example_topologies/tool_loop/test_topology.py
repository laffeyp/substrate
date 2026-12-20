# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the tool loop with the calculator: its steps, its failed calls, its budget and its end."""

import msgspec
import pytest

from example_topologies.tool_loop import (
    FinalAnswer,
    ToolCall,
    ToolLoop,
    ToolProgress,
    ToolResult,
    listed,
    scripted_step,
)
from substrate import RunStatus, Topology, all_divergences, read_record
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import ProducerEmittedInvalidEvent, ProducerFailed, ProducerStarted
from substrate_testing.time_budget import run_as_recorded
from substrate_tools import Tool
from substrate_tools.calculator import CALCULATOR
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings


def _loop(*calls, tools=CALCULATOR, **settings):
    return ToolLoop(model_step=scripted_step(listed(calls)), tools=tools, **settings)


def _usual_loop():
    return ToolLoop(model_step=scripted_step(), tools=CALCULATOR)


def _tool(run, *, deterministic):
    return Tool("probe", "probe()", deterministic, run)


@pytest.mark.timeout(15)
async def test_the_model_calls_the_tools_and_answers(tmp_path):
    result = await _usual_loop().run(tmp_path)
    events = list(read_record(tmp_path))

    calls = [(call.tool, call.args) for call in recorded(tmp_path, ToolCall)]
    started = {start.producer.kind for start in recorded(tmp_path, ProducerStarted)}
    assert calls == [("add", [2, 3]), ("mul", [5, 4])]
    assert result.status is RunStatus.FINALISED
    assert [result.output for result in recorded(tmp_path, ToolResult)] == [5, 20]
    assert all(result.ok for result in recorded(tmp_path, ToolResult))
    assert len(firings(events, "continue")) == 2
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="20", steps=2)]
    assert started == {"model", "tool"}
    assert events[-1]["kind"] == RUN_FINALISED


async def test_each_result_is_given_to_the_model(tmp_path):
    events = await run_as_recorded(tmp_path, _usual_loop)

    results = recorded(tmp_path, ToolResult)
    given = [
        msgspec.convert(firing["payload"]["resolved_input"]["results"], list[ToolResult])
        for firing in firings(events, "continue")
    ]
    assert given == [results[:1], results]


async def test_the_loop_makes_the_calls_of_the_script_it_is_given(tmp_path):
    await _loop(("mul", [6, 7]), ("add", [1, 1]), ("add", [2, 2])).run(tmp_path)

    assert [result.output for result in recorded(tmp_path, ToolResult)] == [42, 2, 4]


@pytest.mark.timeout(15)
@pytest.mark.parametrize("max_steps", [1, 3])
async def test_the_loop_ends_on_an_answer_when_its_steps_are_spent(tmp_path, max_steps):
    calls = [("add", [1, 1])] * 9

    result = await _loop(*calls, max_steps=max_steps).run(tmp_path)
    events = list(read_record(tmp_path))

    assert result.status is RunStatus.FINALISED
    assert len(recorded(tmp_path, ToolCall)) == max_steps
    assert len(firings(events, "continue")) == max_steps - 1
    assert len(firings(events, "wrap-up")) == 1
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="2", steps=max_steps)]
    assert events[-1]["kind"] == RUN_FINALISED


@pytest.mark.parametrize("max_steps", [0, -1])
async def test_a_loop_without_steps_makes_one_call_and_answers(tmp_path, max_steps):
    calls = [("add", [1, 1])] * 9

    events = await run_as_recorded(tmp_path, lambda: _loop(*calls, max_steps=max_steps))

    assert len(recorded(tmp_path, ToolCall)) == 1
    assert firings(events, "continue") == []
    assert len(firings(events, "wrap-up")) == 1
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="2", steps=1)]
    assert events[-1]["kind"] == RUN_FINALISED


@pytest.mark.timeout(15)
@pytest.mark.parametrize(
    ("call", "error"),
    [
        (("divide", [1, 0]), "unknown tool 'divide'"),
        (("add", [1]), "add: missing required argument(s): b"),
    ],
)
async def test_a_call_that_fails_is_a_result_and_ends_the_script(tmp_path, call, error):
    run = await _loop(call, ("add", [1, 1])).run(tmp_path)

    (result,) = recorded(tmp_path, ToolResult)
    (answer,) = recorded(tmp_path, FinalAnswer)
    assert run.status is RunStatus.FINALISED
    assert len(recorded(tmp_path, ToolCall)) == 1
    assert (result.ok, result.output, result.error) == (False, "", error)
    assert answer.text == f"stopped after 1 failed tool call(s): {error}"
    assert recorded(tmp_path, ProducerFailed) == []


@pytest.mark.timeout(15)
async def test_an_answer_that_cannot_be_recorded_is_a_failed_result(tmp_path):
    tools = {"probe": _tool(lambda arguments, context: float("nan"), deterministic=False)}

    run = await _loop(("probe", []), tools=tools).run(tmp_path)

    assert run.status is RunStatus.FINALISED
    assert [result.ok for result in recorded(tmp_path, ToolResult)] == [False]
    assert recorded(tmp_path, ProducerFailed) == []
    assert recorded(tmp_path, ProducerEmittedInvalidEvent) == []


@pytest.mark.timeout(15)
async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _usual_loop)
    second = await run_as_recorded(tmp_path / "second", _usual_loop)

    assert all_divergences(first, second) == []


async def test_three_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _usual_loop)
    for number in (2, 3):
        other = await run_as_recorded(tmp_path / f"run-{number}", _usual_loop)
        assert all_divergences(first, other) == []


def test_the_loop_names_its_parts_and_starts_with_the_model():
    loop = _usual_loop()

    assert isinstance(loop, Topology)
    assert [producer.kind for producer in loop.producers] == ["model", "tool"]
    assert loop.producers[1].emits == (ToolProgress, ToolResult)
    assert [trigger.id for trigger in loop.triggers] == ["run-tool", "continue", "wrap-up"]
    assert [view.wire_name for view in loop.views] == ["results"]
    assert [initial.producer.kind for initial in loop.initial] == ["model"]


@pytest.mark.parametrize(
    ("asked", "tool_is", "loop_is"),
    [(True, True, True), (True, False, False), (False, True, False)],
)
def test_a_loop_can_be_repeated_only_if_every_tool_can(asked, tool_is, loop_is):
    tools = {**CALCULATOR, "probe": _tool(lambda arguments, context: 1, deterministic=tool_is)}

    loop = _loop(tools=tools, deterministic=asked)

    assert {producer.deterministic for producer in loop.producers} == {loop_is}
