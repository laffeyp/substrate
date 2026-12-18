# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A planner's subtasks fire solvers that may spawn further subtasks, up to a depth budget."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.trigger import PerEvent
from substrate.termination.policy import quiescence
from substrate.models.model_call import Responder, ModelRequest
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger

_Body = Callable[[Any], AsyncIterator[Any]]


class _Vocab(StrEnum):
    PLANNER = "planner"
    SOLVER = "solver"
    BUDGET_GUARD = "budget_guard"
    SPAWN_SOLVER = "spawn-solver"
    DEPTH_BUDGET = "depth-budget"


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


def _planner_factory(root_task: str, fanout: int) -> _Body:
    async def plan(_input: Any) -> AsyncIterator[SubtaskProposed]:
        for i in range(fanout):
            yield SubtaskProposed(
                task_id=f"t-1-{i}",
                task=f"{root_task} :: part {i}",
                parent_task_id=None,
                depth=1,
            )

    return plan


def _solver_factory(max_depth: int, fanout: int, responder: Responder, runaway: bool) -> _Body:
    async def solve(inp: Any) -> AsyncIterator[Any]:
        task_id = str(inp.get("task_id", "?")) if hasattr(inp, "get") else "?"
        task = str(inp.get("task", "")) if hasattr(inp, "get") else ""
        depth = int(inp.get("depth", 1)) if hasattr(inp, "get") else 1
        decomposes = runaway or depth < max_depth
        if decomposes:
            for i in range(fanout):
                yield SubtaskProposed(
                    task_id=f"{task_id}-{i}",
                    task=f"{task} / sub {i}",
                    parent_task_id=task_id,
                    depth=depth + 1,
                )
        else:
            yield SolutionReached(
                task_id=task_id,
                solution=(await responder.respond(ModelRequest(prompt=f"solve: {task}"))).text,
            )

    return solve


def _guard_factory() -> _Body:
    async def guard(inp: Any) -> AsyncIterator[DepthBudgetExceeded]:
        yield DepthBudgetExceeded(
            at_task_id=str(inp.get("at_task_id", "?")) if hasattr(inp, "get") else "?",
            depth=int(inp.get("depth", 0)) if hasattr(inp, "get") else 0,
            budget=int(inp.get("budget", 0)) if hasattr(inp, "get") else 0,
        )

    return guard


def recursive_decomposition_topology(
    root_task: str = "build a feature",
    *,
    solver_model: Responder,
    max_depth: int = 4,
    fanout: int = 2,
    runaway: bool = False,
    deterministic: bool = True,
) -> Topology:

    planner = Producer(
        _planner_factory(root_task, fanout),
        (SubtaskProposed,),
        name=_Vocab.PLANNER,
        deterministic=deterministic,
    )
    solver = Producer(
        _solver_factory(max_depth, fanout, solver_model, runaway),
        (SubtaskProposed, SolutionReached),
        name=_Vocab.SOLVER,
        deterministic=deterministic,
    )
    budget_guard = Producer(
        _guard_factory(),
        (DepthBudgetExceeded,),
        name=_Vocab.BUDGET_GUARD,
        deterministic=deterministic,
    )
    return Topology(
        producers=(planner, solver, budget_guard),
        triggers=(
            Trigger(
                on=SubtaskProposed,
                start=solver,
                when=lambda c: c.event.depth <= max_depth,
                input=lambda c: {
                    "task_id": c.event.task_id,
                    "task": c.event.task,
                    "depth": c.event.depth,
                },
                policy=PerEvent(),
                name=_Vocab.SPAWN_SOLVER,
            ),
            Trigger(
                on=SubtaskProposed,
                start=budget_guard,
                when=lambda c: c.event.depth > max_depth,
                input=lambda c: {
                    "at_task_id": c.event.task_id,
                    "depth": c.event.depth,
                    "budget": max_depth,
                },
                policy=PerEvent(),
                name=_Vocab.DEPTH_BUDGET,
            ),
        ),
        initial=(Initial(planner, None),),
        termination=quiescence(),
    )
