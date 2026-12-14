# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Grade producer factory — Sprint 195 (roadmap v2 S6, part 1 of 2).

A substrate producer that wraps `assay/swebench.py::run_swebench_one` and emits a single
`GradeResult` event onto the run's bus after the harness call terminates. Consumers wire
this producer via a trigger on `SelectedPatch` so the topology's own record carries the
grade rather than an external oracle running Docker after the fact.

`run_swebench_one` is a blocking subprocess call (Sprint 193 already emits typed harness
events to stderr for the boundary). The producer runs the blocking call via
`asyncio.to_thread` so the topology's event loop stays live during grade wall-clock.

Consumer sprint (Sprint 196) wires this producer into `swebench_solve_and_grade_topology`
and adds `SwebenchLogProjectionOracle` reading `GradeResult`. This sprint lands the
primitive; Sprint 196 lands the live consumer per WORKING_AGREEMENT § Primitive-plus-consumer.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from pathlib import Path
from typing import Any

from research.swebench.harness import HarnessOutcome, run_swebench_one
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Once, Producer, Trigger
from substrate.evaluation.assay_format import Verdict as _V

_Factory = Callable[[], Any]


class _GradeKind(StrEnum):
    GRADER = "grader"


class _GradeTrig(StrEnum):
    GRADE = "grade"


def grade_producer_factory(
    *,
    instance_id: str,
    dataset_name: str,
    model_name: str,
    run_id: str,
    report_dir: Path | str,
    timeout_seconds: int,
    split: str = "test",
    namespace: str = "swebench",
) -> _Factory:

    async def grade(inp: Any) -> AsyncIterator[GradeResult]:
        model_patch = str(inp.get("model_patch", "")) if hasattr(inp, "get") else ""

        outcome: HarnessOutcome = await asyncio.to_thread(
            run_swebench_one,
            instance_id,
            model_patch,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=run_id,
            report_dir=report_dir,
            timeout_seconds=timeout_seconds,
            split=split,
            namespace=namespace,
        )

        verdict_wire = {
            _V.PASS: "pass",
            _V.FAIL: "fail",
            _V.NO_VERDICT: "no_verdict",
        }[outcome.verdict]
        yield GradeResult(
            instance_id=instance_id,
            verdict=verdict_wire,
            reason=outcome.reason,
        )

    return lambda: grade


def grade_piece(
    *,
    instance_id: str,
    dataset_name: str,
    model_name: str,
    run_id: str,
    report_dir: Path | str,
    timeout_seconds: int,
    split: str = "test",
    namespace: str = "swebench",
) -> tuple[Producer[Any, Any], Trigger[SelectedPatch, Any]]:
    grader: Producer[Any, Any] = Producer(
        grade_producer_factory(
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=run_id,
            report_dir=report_dir,
            timeout_seconds=timeout_seconds,
            split=split,
            namespace=namespace,
        )(),
        (GradeResult,),
        name=_GradeKind.GRADER,
        deterministic=False,
    )
    grade: Trigger[SelectedPatch, Any] = Trigger(
        on=SelectedPatch,
        start=grader,
        input=lambda c: {"model_patch": c.event.model_patch},
        policy=Once(),
        name=_GradeTrig.GRADE,
    )
    return grader, grade
