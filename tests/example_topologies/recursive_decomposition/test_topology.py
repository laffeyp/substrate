# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that one Trigger starts the solvers of every depth and that the budget stops the rest."""

import pytest

from example_topologies.prompts import prompt_environment
from example_topologies.recursive_decomposition import (
    DepthBudgetExceeded,
    RecursiveDecomposition,
    SolutionReached,
    SubtaskProposed,
)
from substrate import all_divergences, assert_replayable
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import ProducerStarted
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelUsage
from substrate_testing.time_budget import run_as_recorded
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings


def _decomposition(depth=2, fanout=2, depth_budget=4):
    return RecursiveDecomposition(
        "build a feature",
        solver=DeterministicResponder(seed=3),
        prompts=prompt_environment("example_topologies.recursive_decomposition"),
        depth=depth,
        fanout=fanout,
        depth_budget=depth_budget,
        deterministic=True,
    )


def _solver_depths(events):
    return [
        firing["payload"]["resolved_input"]["depth"] for firing in firings(events, "spawn-solver")
    ]


def test_the_names_of_producers_and_triggers_are_fixed():
    decomposition = _decomposition()

    assert [producer.kind for producer in decomposition.producers] == [
        "planner",
        "solver",
        "budget_guard",
    ]
    assert [trigger.id for trigger in decomposition.triggers] == ["spawn-solver", "depth-budget"]


async def test_one_trigger_starts_the_solvers_of_every_depth(tmp_path):
    events = await run_as_recorded(tmp_path, _decomposition)

    assert sorted(_solver_depths(events)) == [1, 1, 2, 2, 2, 2]
    assert recorded(tmp_path, DepthBudgetExceeded) == []
    assert events[-1]["kind"] == RUN_FINALISED


async def test_a_subtask_names_the_one_it_was_cut_from(tmp_path):
    await run_as_recorded(tmp_path, _decomposition)

    proposed = recorded(tmp_path, SubtaskProposed)
    first = {subtask.task_id for subtask in proposed if subtask.depth == 1}
    assert [subtask.parent_task_id for subtask in proposed if subtask.depth == 1] == [None, None]
    assert {subtask.parent_task_id for subtask in proposed if subtask.depth == 2} == first


@pytest.mark.parametrize(("depth", "fanout"), [(1, 3), (2, 2), (3, 4)])
async def test_every_subtask_of_the_last_depth_is_solved(tmp_path, depth, fanout):
    await run_as_recorded(tmp_path, lambda: _decomposition(depth=depth, fanout=fanout))

    started = [start.producer.kind for start in recorded(tmp_path, ProducerStarted)]
    assert len(recorded(tmp_path, SolutionReached)) == fanout**depth
    assert len(recorded(tmp_path, ModelUsage)) == fanout**depth
    assert started.count("solver") == sum(fanout**level for level in range(1, depth + 1))


@pytest.mark.parametrize("depth_budget", [1, 2])
async def test_a_recursion_past_its_budget_is_stopped_and_recorded(tmp_path, depth_budget):
    events = await run_as_recorded(
        tmp_path, lambda: _decomposition(depth=9, depth_budget=depth_budget)
    )

    exceeded = recorded(tmp_path, DepthBudgetExceeded)
    assert len(exceeded) == 2 ** (depth_budget + 1)
    assert {(stop.depth, stop.budget) for stop in exceeded} == {(depth_budget + 1, depth_budget)}
    assert max(_solver_depths(events)) == depth_budget
    assert events[-1]["kind"] == RUN_FINALISED


async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", _decomposition)
    second = await run_as_recorded(tmp_path / "second", _decomposition)

    assert all_divergences(first, second) == []


async def test_a_feature_is_split_to_depth_four_and_deterministic_unless_told_otherwise(tmp_path):
    decomposition = RecursiveDecomposition(
        solver=DeterministicResponder(seed=3),
        prompts=prompt_environment("example_topologies.recursive_decomposition"),
    )

    await decomposition.run(tmp_path)

    assert recorded(tmp_path, SubtaskProposed)[0].task == "build a feature :: part 0"
    assert len(recorded(tmp_path, SolutionReached)) == 2**4
    assert_replayable(tmp_path, "3a")
