# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Producer and Trigger that grade a SelectedPatch with the SWE-bench harness."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct, convert

from research.swebench.harness import HarnessOutcome, run_swebench_one
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Once, Producer, Trigger


class _GradeKind(StrEnum):
    GRADER = "grader"


class _GradeTrig(StrEnum):
    GRADE = "grade"


class _PatchToGrade(Struct, frozen=True):
    model_patch: str


def grade_producer_factory(
    instance_id: str, run_harness: Callable[[str], HarnessOutcome]
) -> Callable[[dict[str, object]], AsyncIterator[GradeResult]]:
    async def grade(given: dict[str, object]) -> AsyncIterator[GradeResult]:
        patch = convert(given, _PatchToGrade).model_patch
        outcome = await asyncio.to_thread(run_harness, patch)
        yield GradeResult(
            instance_id=instance_id, verdict=outcome.verdict.value, reason=outcome.reason
        )

    return grade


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
    def run_harness(model_patch: str) -> HarnessOutcome:
        return run_swebench_one(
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

    grader: Producer[Any, Any] = Producer(
        grade_producer_factory(instance_id, run_harness),
        (GradeResult,),
        name=_GradeKind.GRADER,
        deterministic=False,
    )
    grade: Trigger[SelectedPatch, Any] = Trigger(
        on=SelectedPatch,
        start=grader,
        input=lambda context: {"model_patch": context.event.model_patch},
        policy=Once(),
        name=_GradeTrig.GRADE,
    )
    return grader, grade
