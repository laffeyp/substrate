# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the included tool loop runs the calculator's tools until the model answers."""

import msgspec

from examples.tool_loop import ToolLoop
from examples.tool_loop.ci_configuration import TASK, scripted_model
from substrate import all_divergences
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import ProducerStarted
from substrate.testing_support.time_budget import run_as_recorded
from substrate.topologies.tool_loop import FinalAnswer, ToolCall, ToolResult
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _loop(max_steps=4):
    return ToolLoop(TASK, model=scripted_model(), max_steps=max_steps, deterministic=True)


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
