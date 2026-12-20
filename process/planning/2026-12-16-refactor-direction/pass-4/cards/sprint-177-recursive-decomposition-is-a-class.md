---
id: 177
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 177 — recursive decomposition is a named Topology

## scope

The package `examples/recursive_decomposition/` is created with `topology.py`, which holds the class `RecursiveDecomposition`, its three events and its Producers' bodies. The depth at which a subtask is solved and the depth that is allowed are now two numbers. Its template comes in card 178.

## prerequisites

- 004 (installs Jinja2 with `dev`)
- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/recursive_decomposition.py`, the old form
- `src/substrate/predicate/predicate.py`
- `tests/topology/test_run.py`, the pattern of a named Topology

## signal contract

### Emits

- `SubtaskProposed` (task_id, task, parent_task_id, depth), `SolutionReached` (task_id, solution), `DepthBudgetExceeded` (at_task_id, depth, budget), and `ModelUsage`, the library's, before each `SolutionReached`, when the class is run

### Consumes

- the files under `context_files`

### Invariants

- The old module is unchanged and works.
- The kinds of the Producers are still `planner`, `solver` and `budget_guard`, and the Triggers `spawn-solver` and `depth-budget`.

## artifact contract

### Files created

- `examples/recursive_decomposition/__init__.py`
- `examples/recursive_decomposition/topology.py`

### Files modified

- none

### Edits

**`examples/recursive_decomposition/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Recursive decomposition: a task is cut into subtasks until each is small enough to solve."""

from .topology import (
    DepthBudgetExceeded,
    RecursiveDecomposition,
    SolutionReached,
    SubtaskProposed,
)

__all__ = [
    "DepthBudgetExceeded",
    "RecursiveDecomposition",
    "SolutionReached",
    "SubtaskProposed",
]
```

**`examples/recursive_decomposition/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A planner's subtasks start solvers that may propose further subtasks, up to a depth budget."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from substrate import Ctx, Initial, Predicate, Producer, Topology, Trigger
from substrate.models.model_call import ModelRequest, ModelUsage, Responder


class SubtaskProposed(Struct, frozen=True):
    task_id: str
    task: str
    parent_task_id: str | None
    depth: int


class SolutionReached(Struct, frozen=True):
    task_id: str
    solution: str


class DepthBudgetExceeded(Struct, frozen=True):
    at_task_id: str
    depth: int
    budget: int


class _ProducerName(StrEnum):
    PLANNER = "planner"
    SOLVER = "solver"
    BUDGET_GUARD = "budget_guard"


class _TriggerName(StrEnum):
    SPAWN_SOLVER = "spawn-solver"
    DEPTH_BUDGET = "depth-budget"


class RecursiveDecomposition(Topology):
    def __init__(
        self,
        task: str,
        *,
        solver: Responder,
        prompts: Environment,
        depth: int = 2,
        fanout: int = 2,
        depth_budget: int = 4,
        deterministic: bool = False,
    ) -> None:
        _refuse_below(1, "depth", depth)
        _refuse_below(1, "fanout", fanout)
        _refuse_below(0, "depth_budget", depth_budget)
        planner = Producer(
            _planner(fanout),
            (SubtaskProposed,),
            name=_ProducerName.PLANNER,
            deterministic=deterministic,
        )
        subtask_solver = Producer(
            _solver(solver, prompts, depth, fanout),
            (SubtaskProposed, SolutionReached, ModelUsage),
            name=_ProducerName.SOLVER,
            deterministic=deterministic,
        )
        budget_guard = Producer(
            _budget_guard(depth_budget),
            (DepthBudgetExceeded,),
            name=_ProducerName.BUDGET_GUARD,
            deterministic=deterministic,
        )
        is_within_budget = _is_within(depth_budget)
        super().__init__(
            producers=(planner, subtask_solver, budget_guard),
            triggers=(
                Trigger(
                    on=SubtaskProposed,
                    start=subtask_solver,
                    when=is_within_budget,
                    input=lambda context: context.event,
                    name=_TriggerName.SPAWN_SOLVER,
                ),
                Trigger(
                    on=SubtaskProposed,
                    start=budget_guard,
                    when=~is_within_budget,
                    input=lambda context: context.event,
                    name=_TriggerName.DEPTH_BUDGET,
                ),
            ),
            initial=(Initial(planner, task),),
        )


def _refuse_below(least: int, name: str, number: int) -> None:
    if number < least:
        raise ValueError(f"{name} must be >= {least}, got {number}")


def _is_within(depth_budget: int) -> Predicate[Ctx[SubtaskProposed]]:
    return Predicate(lambda context: context.event.depth <= depth_budget)


def _planner(fanout: int) -> Callable[[str], AsyncIterator[SubtaskProposed]]:

    async def plan(task: str) -> AsyncIterator[SubtaskProposed]:
        for part in range(fanout):
            yield SubtaskProposed(
                task_id=f"t-1-{part}", task=f"{task} :: part {part}", parent_task_id=None, depth=1
            )

    return plan


def _solver(
    responder: Responder, prompts: Environment, depth: int, fanout: int
) -> Callable[[SubtaskProposed], AsyncIterator[SubtaskProposed | ModelUsage | SolutionReached]]:

    async def solve(
        subtask: SubtaskProposed,
    ) -> AsyncIterator[SubtaskProposed | ModelUsage | SolutionReached]:
        if subtask.depth < depth:
            for part in range(fanout):
                yield _part_of(subtask, part)
            return
        prompt = prompts.get_template("solve.j2").render(task=subtask.task)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield SolutionReached(task_id=subtask.task_id, solution=reply.text)

    return solve


def _part_of(subtask: SubtaskProposed, part: int) -> SubtaskProposed:
    return SubtaskProposed(
        task_id=f"{subtask.task_id}-{part}",
        task=f"{subtask.task} / sub {part}",
        parent_task_id=subtask.task_id,
        depth=subtask.depth + 1,
    )


def _budget_guard(
    depth_budget: int,
) -> Callable[[SubtaskProposed], AsyncIterator[DepthBudgetExceeded]]:

    async def guard(subtask: SubtaskProposed) -> AsyncIterator[DepthBudgetExceeded]:
        yield DepthBudgetExceeded(
            at_task_id=subtask.task_id, depth=subtask.depth, budget=depth_budget
        )

    return guard
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.recursive_decomposition import RecursiveDecomposition"`
- `sh -c '! grep -n "runaway" examples/recursive_decomposition/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/recursive_decomposition` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/recursive_decomposition` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/recursive_decomposition` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/recursive_decomposition` returns 0

## observation contract

Cards 179, 180, 182 and 183 observe the class.

## rules

- 12: `Predicate` and its `~`, so the two Triggers share one rule and cannot disagree.
- 14: the flag `runaway`, which switched the solver between two jobs, is gone.
- 16: the planner is handed the task, and the solver and the guard the event `SubtaskProposed` itself.
- 18: prompts and the model are handed in.
- 19: a depth or a fan-out below 1 is refused, because the planner's subtasks are at depth 1 and a task cut into nothing is never solved. So is a budget below 0. A budget of 0 is allowed: no solver starts, and the guard records each subtask.

## done criteria

The class builds its parts from typed parameters, and a run whose depth is over its budget is stated with two numbers.

## notes

In the old module `max_depth` was both the depth at which a solver stops cutting and the depth the Trigger allows, so a flag was needed to show the budget at work. `depth` and `depth_budget` are those two facts. A recursion that runs away is one with `depth` over `depth_budget`. The default budget is the old default, 4; the default depth is that of the CI configuration, 2.

The solver yields the usage of its model call, as `code_evolution` did already. It names the model, so the record says which model answered.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] Later cards hold the observation.
- [x] Two files, one concept.
