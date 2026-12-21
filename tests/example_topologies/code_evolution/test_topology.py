# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each generation breeds once, from programs that passed the gate, to the cheapest."""

import os

import msgspec
import pytest

from example_topologies.code_evolution import CodeEvolution, Evolved, Exhausted, Fitness, Genome
from example_topologies.code_evolution.cost import NO_COST, syntax_cost
from example_topologies.code_evolution.selection import Selection
from example_topologies.prompts import prompt_environment
from substrate.event.lifecycle import ProducerFailed, ProducerStarted
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelUsage
from substrate_testing.time_budget import run_as_recorded
from example_topologies.coding_flow.task import CodingTask, kvstore_task
from tests.support.model_call_stubs import Remembers
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

_PROGRAM = "def f(x: int) -> int:\n    return x + 1"
_GOOD = f"# path: inc.py\n```python\n{_PROGRAM}\n```\n"
_WRONG = _GOOD.replace("x + 1", "x + 2")
_TASK = CodingTask(
    name="inc",
    spec="Write `def f(x: int) -> int` in inc.py.",
    gate="ruff check . && mypy --strict . && python -m pytest -c /dev/null -q",
    fixtures={
        "test_dev.py": "from inc import f\n\n\ndef test_inc() -> None:\n    assert f(1) == 2\n"
    },
    ci_good="",
    ci_bad="",
)


def _evolution(*replies, generations, task=_TASK, **options):
    return CodeEvolution(
        task,
        responders=[DeterministicResponder(menu=[reply]) for reply in replies],
        prompts=prompt_environment("example_topologies.code_evolution"),
        selection=Selection(max_generations=generations, patience=5),
        candidates=len(replies),
        deterministic=True,
        **options,
    )


def test_the_names_of_the_parts_are_fixed():
    evolution = _evolution(_GOOD, generations=1)

    assert [producer.kind for producer in evolution.producers] == [
        "seed",
        "mutate",
        "evaluate",
        "breed",
    ]
    assert [trigger.id for trigger in evolution.triggers] == [
        "mutate-on-spawn",
        "evaluate-on-genome",
        "breed-ready-on-fitness",
    ]
    assert [view.wire_name for view in evolution.views] == [
        "kind-buffer-genome",
        "kind-buffer-fitness",
    ]


async def test_the_search_ends_on_the_cheapest_program_at_its_cost(tmp_path):
    await run_as_recorded(tmp_path, lambda: _evolution(_GOOD, generations=2))

    cost = syntax_cost({"inc.py": _PROGRAM})
    started = {start.producer.kind for start in recorded(tmp_path, ProducerStarted)}
    assert recorded(tmp_path, Evolved) == [Evolved(gen=1, slot=0, cost=cost)]
    assert len(recorded(tmp_path, ModelUsage)) == 2
    assert started == {"seed", "mutate", "evaluate", "breed"}


async def test_a_program_that_fails_the_gate_is_no_parent(tmp_path):
    await run_as_recorded(tmp_path, lambda: _evolution(_WRONG, _GOOD, generations=2))

    genomes = recorded(tmp_path, Genome)
    assert Fitness(gen=1, slot=0, correct=False, cost=NO_COST) in recorded(tmp_path, Fitness)
    assert [genome.parent_ids for genome in genomes if genome.gen == 1] == [(), ()]
    assert [genome.parent_ids for genome in genomes if genome.gen == 2] == [((1, 1),), ((1, 1),)]


async def test_a_search_in_which_nothing_passes_is_exhausted(tmp_path):
    await run_as_recorded(tmp_path, lambda: _evolution("No code.", generations=2))

    assert recorded(tmp_path, Exhausted) == [Exhausted(gens=2, best_cost=NO_COST)]
    assert recorded(tmp_path, Evolved) == []


async def test_the_cost_is_the_one_the_caller_measures(tmp_path):
    def length(files):
        return sum(map(len, files.values()))

    await run_as_recorded(tmp_path, lambda: _evolution(_GOOD, generations=1, cost=length))

    (scored,) = recorded(tmp_path, Fitness)
    assert scored.cost == length({"inc.py": _PROGRAM})


async def test_a_program_that_passes_and_has_no_cost_is_still_the_answer(tmp_path):
    unmeasured = _evolution(_GOOD, generations=1, cost=lambda files: NO_COST)

    await run_as_recorded(tmp_path, lambda: unmeasured)

    assert recorded(tmp_path, Fitness) == [Fitness(gen=1, slot=0, correct=True, cost=NO_COST)]
    assert recorded(tmp_path, Evolved) == [Evolved(gen=1, slot=0, cost=NO_COST)]


@pytest.mark.parametrize(("seconds", "passes"), [(0.2, False), (60.0, True)])
async def test_a_gate_that_takes_too_long_fails(tmp_path, seconds, passes):
    slow = msgspec.structs.replace(_TASK, gate="sleep 1")

    await run_as_recorded(
        tmp_path, lambda: _evolution(_GOOD, generations=1, task=slow, timeout=seconds)
    )

    assert [scored.correct for scored in recorded(tmp_path, Fitness)] == [passes]


@pytest.mark.parametrize(("word", "passes"), [("yes", True), ("no", False)])
async def test_the_gate_runs_in_the_environment_it_is_given(tmp_path, word, passes):
    asks = msgspec.structs.replace(_TASK, gate='test "$ANSWER" = yes')
    environment = {**os.environ, "ANSWER": word}

    await run_as_recorded(
        tmp_path,
        lambda: _evolution(_GOOD, generations=1, task=asks, environment=environment),
    )

    assert [scored.correct for scored in recorded(tmp_path, Fitness)] == [passes]


async def test_without_a_task_it_evolves_the_key_value_store(tmp_path):
    model = Remembers("No code.")
    evolution = CodeEvolution(
        responders=[model],
        prompts=prompt_environment("example_topologies.code_evolution"),
        selection=Selection(max_generations=1),
        candidates=1,
    )

    await run_as_recorded(tmp_path, lambda: evolution)

    assert model.requests[0].prompt == kvstore_task().spec


async def test_a_generation_breeds_once_after_its_last_fitness(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _evolution(_GOOD, _GOOD, generations=3))

    fired = firings(events, "breed-ready-on-fitness")
    last_fitness = {
        event["payload"]["gen"]: event["seq"] for event in events if event["kind"] == "Fitness"
    }
    assert recorded(tmp_path, ProducerFailed) == []
    assert [firing["payload"]["resolved_input"]["gen"] for firing in fired] == [1, 2, 3]
    assert len(recorded(tmp_path, Fitness)) == 6
    assert all(
        firing["seq"] > seq for firing, seq in zip(fired, last_fitness.values(), strict=True)
    )


async def test_the_two_best_breed_for_four_generations_unless_told_otherwise(tmp_path):
    evolution = CodeEvolution(
        msgspec.structs.replace(_TASK, gate="true"),
        responders=[DeterministicResponder(menu=[_GOOD])],
        prompts=prompt_environment("example_topologies.code_evolution"),
        candidates=3,
    )

    await evolution.run(tmp_path)

    parents = {genome.gen: len(genome.parent_ids) for genome in recorded(tmp_path, Genome)}
    assert parents == {1: 0, 2: 2, 3: 2, 4: 2}
