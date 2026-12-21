# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A planner's subtasks start solvers that may propose further subtasks, up to a depth budget."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from substrate import Ctx, Initial, Predicate, Producer, Topology, Trigger
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder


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
        task: str = "build a feature",
        *,
        solver: Responder,
        prompts: Environment,
        depth: int = 4,
        fanout: int = 2,
        depth_budget: int = 4,
        deterministic: bool = True,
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
