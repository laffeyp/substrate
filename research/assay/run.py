# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs each arm of a suite on each case, grades the record, and collects the per-cell results."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Coroutine, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from msgspec import Struct

from research.assay.oracle import Envelope, Oracle, Result
from research.assay.suite import Arm, Case, Suite
from substrate import Runtime, read_record
from substrate_assays.assay_format import CellSource, Verdict


class UsageTotals(Struct, frozen=True):
    prompt_tokens: int
    completion_tokens: int
    inference_ms: int
    model_calls: int
    estimated: bool


_ZERO_USAGE = UsageTotals(0, 0, 0, 0, False)


@dataclass(frozen=True)
class CaseResult:
    arm: str
    role: str
    case_id: str
    trial: int
    result: Result
    usage: UsageTotals
    elapsed_ms: int
    root: str
    reproduction: str = ""


class PerCellBudget(Struct, frozen=True):
    time_s: float
    reason: str = ""


@dataclass(frozen=True)
class CellOutcome:
    arm: Arm
    case: Case
    trial: int
    source: CellSource
    root: str
    result: Result | None = None
    usage: UsageTotals | None = None
    elapsed_ms: int = 0
    reproduction: str = ""
    exception: BaseException | None = None
    exception_reason: str = ""
    halt: bool = False
    budget: PerCellBudget | None = None


CellClassifier = Callable[[BaseException], tuple[str, bool]]


OutcomeHook = Callable[[CellOutcome], Awaitable[None]]


class _Cell:
    def __init__(self, arm: Arm, case: Case, trial: int) -> None:
        self._arm = arm
        self._case = case
        self._trial = trial

    @property
    def arm(self) -> Arm:
        return self._arm

    @property
    def case(self) -> Case:
        return self._case

    @property
    def trial(self) -> int:
        return self._trial

    @property
    def name(self) -> str:
        return cell_name(self.arm.name, self.case.case_id, self.trial)


def cell_name(arm: str, case_id: str, trial: int) -> str:
    return f"{arm}__{case_id}__t{trial}"


async def run_suite(suite: Suite, root_dir: Path | str, *, trials: int = 1) -> list[CaseResult]:
    base = Path(root_dir)
    return [
        await run_arm_on_case(cell.arm, cell.case, suite.oracle, base / cell.name, trial=cell.trial)
        for cell in _cells(suite, trials)
    ]


def _cells(suite: Suite, trials: int) -> list[_Cell]:
    return [
        _Cell(arm, case, trial)
        for arm in suite.arms
        for case in suite.cases
        for trial in range(trials)
    ]


async def run_arm_on_case(
    arm: Arm, case: Case, oracle: Oracle, root: Path | str, *, trial: int = 0
) -> CaseResult:
    topology = arm.build(case)
    started = time.monotonic()
    await Runtime(root).run(topology)
    elapsed_ms = int((time.monotonic() - started) * 1000)
    record, result = await asyncio.to_thread(_graded_record, root, case, oracle)
    return CaseResult(
        arm=arm.name,
        role=arm.role,
        case_id=case.case_id,
        trial=trial,
        result=result,
        usage=_sum_usage(record),
        elapsed_ms=elapsed_ms,
        root=str(root),
        reproduction=project_reproduction_for_selected(record),
    )


def _graded_record(root: Path | str, case: Case, oracle: Oracle) -> tuple[list[Envelope], Result]:
    record: list[Envelope] = list(read_record(root))
    return record, oracle.grade(record, case.ground_truth)


def _sum_usage(record: Sequence[Envelope]) -> UsageTotals:
    usages = [event["payload"] for event in record if event["kind"] == "ModelUsage"]
    return UsageTotals(
        prompt_tokens=sum(int(usage["prompt_tokens"]) for usage in usages),
        completion_tokens=sum(int(usage["completion_tokens"]) for usage in usages),
        inference_ms=sum(int(usage["wall_ms"]) for usage in usages),
        model_calls=len(usages),
        estimated=any(bool(usage.get("estimated", False)) for usage in usages),
    )


def project_reproduction_for_selected(record: Sequence[Envelope]) -> str:
    selected = [event["payload"] for event in record if event["kind"] == "SelectedPatch"]
    if not selected:
        return ""
    slot = int(selected[-1].get("slot", -1))
    matching = [
        event["payload"]
        for event in record
        if event["kind"] == "TestResults" and int(event["payload"].get("slot", -2)) == slot
    ]
    return str(matching[-1].get("reproduction", "")) if matching else ""


async def run_suite_with_salvage(
    suite: Suite,
    root_dir: Path | str,
    *,
    trials: int = 1,
    concurrency: int = 1,
    salvage_dir: Path | str | None = None,
    is_salvageable: Callable[[Path], bool] = Path.exists,
    budget_for_cell: Callable[[Arm, Case], PerCellBudget] | None = None,
    classify_exception: CellClassifier | None = None,
    on_outcome: OutcomeHook | None = None,
    skip: Callable[[Arm, Case, int], bool] | None = None,
) -> list[CellOutcome]:
    budget_of = budget_for_cell or _default_budget_for_cell
    classify = classify_exception or _halt_on_any_error
    gate = asyncio.Semaphore(max(1, concurrency))
    reporting = asyncio.Lock()
    outcomes: list[CellOutcome] = []

    async def settle(cell: _Cell) -> None:
        async with gate:
            budget = budget_of(cell.arm, cell.case)
            salvaged = Path(salvage_dir) / cell.name if salvage_dir else None
            if salvaged is not None and is_salvageable(salvaged):
                outcome = await _grade_again(cell, salvaged, suite.oracle, budget, classify)
            else:
                root = Path(root_dir) / cell.name
                outcome = await _run_cell(cell, root, suite.oracle, budget, classify)
            async with reporting:
                outcomes.append(outcome)
                if on_outcome is not None:
                    await on_outcome(outcome)
            if outcome.halt and outcome.exception is not None:
                raise outcome.exception

    wanted = [
        cell
        for cell in _cells(suite, trials)
        if skip is None or not skip(cell.arm, cell.case, cell.trial)
    ]
    failure = await first_failure(settle(cell) for cell in wanted)
    if failure is not None:
        raise failure
    return outcomes


def _default_budget_for_cell(_arm: Arm, _case: Case) -> PerCellBudget:
    return PerCellBudget(time_s=1800.0, reason="default")


def _halt_on_any_error(_error: BaseException) -> tuple[str, bool]:
    return ("unclassified_error", True)


async def first_failure(work: Iterable[Coroutine[None, None, None]]) -> Exception | None:
    try:
        async with asyncio.TaskGroup() as group:
            for piece in work:
                group.create_task(piece)
    except ExceptionGroup as failures:
        return failures.exceptions[0]
    return None


async def _grade_again(
    cell: _Cell, root: Path, oracle: Oracle, budget: PerCellBudget, classify: CellClassifier
) -> CellOutcome:
    try:
        record, result = await asyncio.to_thread(_graded_record, root, cell.case, oracle)
        return CellOutcome(
            arm=cell.arm,
            case=cell.case,
            trial=cell.trial,
            source=CellSource.SALVAGE,
            root=str(root),
            result=result,
            usage=_ZERO_USAGE,
            reproduction=project_reproduction_for_selected(record),
            budget=budget,
        )
    except Exception as error:  # noqa: BLE001 — the cell boundary: any error is classified into the report or halts the sweep
        return _failed_outcome(cell, root, budget, classify, error)


async def _run_cell(
    cell: _Cell, root: Path, oracle: Oracle, budget: PerCellBudget, classify: CellClassifier
) -> CellOutcome:
    try:
        async with asyncio.timeout(budget.time_s):
            run = await run_arm_on_case(cell.arm, cell.case, oracle, root, trial=cell.trial)
        return CellOutcome(
            arm=cell.arm,
            case=cell.case,
            trial=cell.trial,
            source=CellSource.RUN,
            root=run.root,
            result=run.result,
            usage=run.usage,
            elapsed_ms=run.elapsed_ms,
            reproduction=run.reproduction,
            budget=budget,
        )
    except Exception as error:  # noqa: BLE001 — the cell boundary: any error is classified into the report or halts the sweep
        return _failed_outcome(cell, root, budget, classify, error)


def _failed_outcome(
    cell: _Cell, root: Path, budget: PerCellBudget, classify: CellClassifier, error: Exception
) -> CellOutcome:
    reason, is_halting = classify(error)
    return CellOutcome(
        arm=cell.arm,
        case=cell.case,
        trial=cell.trial,
        source=CellSource.ERROR,
        root=str(root),
        exception=error,
        exception_reason=reason,
        halt=is_halting,
        budget=budget,
    )


def verdict_for_outcome(outcome: CellOutcome) -> Verdict:
    if outcome.result is not None:
        return outcome.result.verdict
    return Verdict.NO_VERDICT
