---
id: 182
status: pending
phase: 4
pass_kind: observation
---

# Sprint 182 — the depths of recursive decomposition are tested

## scope

`tests/examples/recursive_decomposition/test_topology.py` takes the place of `tests/examples/test_recursive_decomposition.py`, whose example it replaces.

## prerequisites

- 008 (creates `examples/prompts.py`)
- 101 (creates `recorded`)
- 177, 178 (the class and its template)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/recursive_decomposition/topology.py`, as card 177 creates it
- `tests/examples/test_recursive_decomposition.py`
- `tests/examples/test_recursive_decomposition_declared.py`
- `tests/examples/test_topology_pressure.py`, lines 176–221
- `src/substrate/testing_support/time_budget.py`
- `tests/support/trigger_firings.py`
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked in the new one.

## artifact contract

### Files created

- `tests/examples/recursive_decomposition/test_topology.py`

### Files modified

- `tests/examples/test_recursive_decomposition.py`, removed

### Edits

**`tests/examples/recursive_decomposition/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that one Trigger starts the solvers of every depth and that the budget stops the rest."""

import pytest

from examples.prompts import prompt_environment
from examples.recursive_decomposition import (
    DepthBudgetExceeded,
    RecursiveDecomposition,
    SolutionReached,
    SubtaskProposed,
)
from substrate import all_divergences
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import ProducerStarted
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage
from substrate.testing_support.time_budget import run_as_recorded
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _decomposition(depth=2, fanout=2, depth_budget=4):
    return RecursiveDecomposition(
        "build a feature",
        solver=DeterministicResponder(seed=3),
        prompts=prompt_environment("examples.recursive_decomposition"),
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
```

**`tests/examples/test_recursive_decomposition.py`**: `git rm tests/examples/test_recursive_decomposition.py`.

### Content assertions

- `sh -c 'test ! -e tests/examples/test_recursive_decomposition.py'`
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/recursive_decomposition/test_topology.py)" -eq 6'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/recursive_decomposition/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/recursive_decomposition/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/recursive_decomposition/test_topology.py tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- The decomposition on a stand-in, at depths 1 to 3 within the budget, and at depth 9 over budgets of 1 and 2.

### Expected runtime signals

- A `SolutionReached` for each subtask of the last depth; past the budget a `DepthBudgetExceeded` for each subtask and no solver; `substrate.RunFinalised` last.

## rules

- 12: `run_as_recorded` and `firings` exist; `recorded`, of card 101, reads the events.
- 21: each test reads the record, as a reader of a run would. The names are read from the Topology's public parts.

## done criteria

The six tests, nine cases in all, pass, and the old file is gone.

## notes

C12, the old checks and their new places: the six firings and their depths are in the second test, the parents in the third, the four solutions and six solver starts in the case (2, 2) of the fourth, and both tests of a runaway in the fifth.

The first test takes over `test_recursive_decomposition_declared.py`, which card 183 removes. The cases (1, 3) and (3, 4), the budget of 1 and the repeated run take over the tests of this example in `test_topology_pressure.py`, which the closing group removes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
