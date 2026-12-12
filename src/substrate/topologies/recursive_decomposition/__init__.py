# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Recursive decomposition topology — planner spawning solvers spawning solvers (Sprint 132).

A planner Producer emits N subtask events; ONE Trigger (PerEvent) on the subtask kind fires a
solver Producer per subtask; a solver may itself emit further subtask events that the SAME
Trigger matches — at any depth, with no per-depth registration (the substrate's recursive-
Trigger property, kernel Decision #17). A depth-budget Trigger gates the recursion: a subtask
proposed beyond `max_depth` does NOT spawn a solver; instead a guard Producer emits a typed
DepthBudgetExceeded event, so the bound is on the log, not silent.

This is the demonstration LangGraph structurally cannot do: its graph is declared statically,
so an unbounded, data-dependent spawn tree has no static shape to declare. Here the tree falls
out of one recursive Trigger and a budget predicate.

DepthBudgetExceeded is an APPLICATION-level kind, not a reserved substrate.* kind (answering
's open question): the runtime cannot know a topology's budget, so the bound is the
topology's to declare and emit. The recursion is bounded BY THE TOPOLOGY (the spawn Trigger's
predicate), verifiable by reading the record — the runaway-prevention test proves a solver that
tries to recurse past the budget is stopped at the boundary.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.kernel.trigger import PerEvent
from substrate.kernel.termination import quiescence
from ...agents.model_call import Responder, ModelRequest
from ...kernel.topology import Initial, Topology
from ...kernel.producer import Producer
from ...kernel.trigger import Trigger

_Body = Callable[[Any], AsyncIterator[Any]]


class _Vocab(StrEnum):
    """The topology's pinned names — a contract on the record, so they pin to a closed enum rather
    than derive from the code. The CI golden master and ``test_recursive_decomposition_topology``
    read the producer kinds (``solver``) and Trigger ids (``spawn-solver``) off the record, so those
    strings are the contract and must not move. A derived planner kind would read ``plan`` (its body
    function), a derived spawn Trigger ``solve-on-subtask-proposed``; pinning keeps the record names
    exactly what the pre-conversion builder wrote."""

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
        # the planner proposes `fanout` root subtasks at depth 1 (children of the root).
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
        # A leaf decision: in CI, a solver at depth < max_depth decomposes (internal node), else
        # it solves (leaf). `runaway` solvers ALWAYS decompose, ignoring the budget — the
        # adversarial case the depth-budget Trigger must contain.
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
    """Build the recursive-decomposition topology as a frozen `Topology`. The planner proposes
    `fanout` subtasks at depth 1; one PerEvent Trigger fires a solver per subtask at any depth;
    solvers below `max_depth` decompose (fanout children at depth+1), at `max_depth` they solve. A
    subtask proposed at depth > max_depth does NOT spawn a solver — a guard Producer emits
    DepthBudgetExceeded instead. Set `runaway=True` to make solvers ignore the budget (the
    adversarial test that the depth-budget Trigger contains the recursion regardless).
    `deterministic` flags kinds for Level-3(a) replay (True in CI).

    Stage 5 of the substrate refactor: the builder-function callback is now a `Topology`
    declaration (design review r3 "Topology construction"). The recursion is unchanged — ONE spawn
    Trigger on `SubtaskProposed` starts the `solver` Producer, which itself emits `SubtaskProposed`
    that the SAME Trigger matches at the next depth, so the spawn tree falls out of the recursive-
    Trigger property exactly as before. Names pin to the closed `_Vocab` enum (the record and the
    structural tests read them); the events equal the pre-conversion builder's under a committed
    derived-name map (only `fingerprint.qualname` differs — the bodies moved from a factory lambda
    to the named `plan` / `solve` / `guard` functions)."""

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
            # ONE Trigger handles every SubtaskProposed at any depth (the recursive-Trigger
            # property): spawn a solver iff the proposed depth is within budget. The solver it
            # starts emits SubtaskProposed again, which this same Trigger matches at depth+1.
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
            # the depth-budget boundary: a subtask proposed beyond max_depth fires the guard (which
            # emits DepthBudgetExceeded) instead of spawning a solver. Same SubtaskProposed kind,
            # the complementary predicate — the recursion is bounded ON THE LOG, not silently
            # dropped.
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
        # quiescence: the run finalises when no Producer is running and no subtask is in flight
        # (all_completed cannot be used — the started count grows as the tree spawns).
        termination=quiescence(),
    )
