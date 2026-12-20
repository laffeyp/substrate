# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the included tool loop runs the calculator's tools until the model answers."""

import msgspec

from example_topologies.tool_loop import (
    FinalAnswer,
    ToolCall,
    ToolLoop,
    ToolResult,
    listed,
    scripted_step,
)
from example_topologies.tool_loop.ci_configuration import TASK, scripted_model
from substrate import all_divergences
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import ProducerStarted
from substrate_testing.time_budget import run_as_recorded
from substrate_tools.calculator import CALCULATOR
from example_topologies.tool_loop.model_step import model_step
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _loop(max_steps=4):
    step = model_step(scripted_model(), CALCULATOR, TASK)
    return ToolLoop(model_step=step, tools=CALCULATOR, max_steps=max_steps)


async def test_the_model_calls_the_tools_and_answers(tmp_path):
    events = await run_as_recorded(tmp_path, _loop)

    results = [(result.tool, result.output) for result in recorded(tmp_path, ToolResult)]
    started = {start.producer.kind for start in recorded(tmp_path, ProducerStarted)}
    assert results == [("add", 5), ("mul", 20)]
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="20", steps=2)]
    assert started == {"model", "tool"}
    assert events[-1]["kind"] == RUN_FINALISED


async def test_each_result_is_given_to_the_model(tmp_path):
    events = await run_as_recorded(tmp_path, _loop)

    results = recorded(tmp_path, ToolResult)
    given = [
        msgspec.convert(firing["payload"]["resolved_input"]["results"], list[ToolResult])
        for firing in firings(events, "continue")
    ]
    assert given == [results[:1], results]


async def test_the_loop_ends_on_an_answer_when_its_steps_are_spent(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _loop(max_steps=1))

    assert len(recorded(tmp_path, ToolCall)) == 1
    assert len(firings(events, "wrap-up")) == 1
    assert len(recorded(tmp_path, FinalAnswer)) == 1


async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _loop)
    second = await run_as_recorded(tmp_path / "second", _loop)

    assert all_divergences(first, second) == []


async def test_the_usual_script_multiplies_what_the_first_tool_gave(tmp_path):
    await ToolLoop(model_step=scripted_step(), tools=CALCULATOR).run(tmp_path)

    calls = [(call.tool, call.args) for call in recorded(tmp_path, ToolCall)]
    results = recorded(tmp_path, ToolResult)
    assert calls == [("add", [2, 3]), ("mul", [results[0].output, 4])]
    assert recorded(tmp_path, FinalAnswer) == [FinalAnswer(text="20", steps=2)]


async def test_the_loop_makes_the_calls_of_the_script_it_is_given(tmp_path):
    script = listed([("mul", [6, 7]), ("add", [1, 1]), ("add", [2, 2])])

    await ToolLoop(model_step=scripted_step(script), tools=CALCULATOR).run(tmp_path)

    assert [result.output for result in recorded(tmp_path, ToolResult)] == [42, 2, 4]


async def test_a_script_stops_at_a_call_that_fails(tmp_path):
    script = listed([("divide", [1, 0]), ("add", [1, 1])])

    await ToolLoop(model_step=scripted_step(script), tools=CALCULATOR).run(tmp_path)

    (answer,) = recorded(tmp_path, FinalAnswer)
    assert len(recorded(tmp_path, ToolCall)) == 1
    assert answer.text.startswith("stopped after 1 failed tool call(s)")
