# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs each arm of a suite on each case, grades the record, and collects the per-cell results."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Sequence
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


class PerCellBudget(Struct, frozen=True):
    time_s: float
    reason: str = ""


CellClassifier = Callable[[BaseException], tuple[str, bool]]

OutcomeHook = Callable[["CellOutcome"], Awaitable[None]]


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


_ZERO_USAGE = UsageTotals(0, 0, 0, 0, False)


def _default_budget_for_cell(_arm: Arm, _case: Case) -> PerCellBudget:
    return PerCellBudget(time_s=1800.0, reason="default")


async def run_suite_with_salvage(
    suite: Suite,
    root_dir: Path | str,
    *,
    trials: int = 1,
    concurrency: int = 1,
    salvage_dir: Path | str | None = None,
    budget_for_cell: Callable[[Arm, Case], PerCellBudget] | None = None,
    classify_exception: CellClassifier | None = None,
    on_outcome: OutcomeHook | None = None,
    skip: Callable[[Arm, Case, int], bool] | None = None,
) -> list[CellOutcome]:
    base = Path(root_dir)
    salv_root = Path(salvage_dir) if salvage_dir else None
    budget_fn = budget_for_cell or _default_budget_for_cell
    sem = asyncio.Semaphore(max(1, concurrency))
    lock = asyncio.Lock()
    outcomes: list[CellOutcome] = []

    todo: list[tuple[Arm, Case, int]] = [
        (arm, case, t)
        for arm in suite.arms
        for case in suite.cases
        for t in range(trials)
        if skip is None or not skip(arm, case, t)
    ]

    async def _one(arm: Arm, case: Case, trial: int) -> None:
        async with sem:
            cell_name = f"{arm.name}__{case.case_id}__t{trial}"
            salv: Path | None = (salv_root / cell_name) if salv_root is not None else None
            root = base / cell_name
            budget = budget_fn(arm, case)
            outcome: CellOutcome

            if salv is not None and salv.exists():
                try:
                    events: list[Envelope] = list(read_record(salv))
                    grade = suite.oracle.grade(events, case.ground_truth)
                    outcome = CellOutcome(
                        arm=arm,
                        case=case,
                        trial=trial,
                        source=CellSource.SALVAGE,
                        root=str(salv),
                        result=grade,
                        usage=_ZERO_USAGE,
                        reproduction=project_reproduction_for_selected(events),
                        budget=budget,
                    )
                except Exception as exc:  # noqa: BLE001 — the cell boundary: any arm or oracle error is classified into the report or halts the sweep
                    reason, halt = _classify_or_halt(classify_exception, exc)
                    outcome = CellOutcome(
                        arm=arm,
                        case=case,
                        trial=trial,
                        source=CellSource.ERROR,
                        root=str(salv),
                        exception=exc,
                        exception_reason=reason,
                        halt=halt,
                        budget=budget,
                    )
            else:
                try:
                    cr = await asyncio.wait_for(
                        run_arm_on_case(arm, case, suite.oracle, root, trial=trial),
                        timeout=budget.time_s,
                    )
                    outcome = CellOutcome(
                        arm=arm,
                        case=case,
                        trial=trial,
                        source=CellSource.RUN,
                        root=cr.root,
                        result=cr.result,
                        usage=cr.usage,
                        elapsed_ms=cr.elapsed_ms,
                        reproduction=cr.reproduction,
                        budget=budget,
                    )
                except Exception as exc:  # noqa: BLE001 — the cell boundary: any arm or oracle error is classified into the report or halts the sweep
                    reason, halt = _classify_or_halt(classify_exception, exc)
                    outcome = CellOutcome(
                        arm=arm,
                        case=case,
                        trial=trial,
                        source=CellSource.ERROR,
                        root=str(root),
                        exception=exc,
                        exception_reason=reason,
                        halt=halt,
                        budget=budget,
                    )

            async with lock:
                outcomes.append(outcome)
                if on_outcome is not None:
                    await on_outcome(outcome)

            if outcome.source is CellSource.ERROR and outcome.halt:
                if outcome.exception is None:
                    raise RuntimeError("a halting cell outcome carries no exception")
                raise outcome.exception

    if todo:
        await asyncio.gather(*(_one(a, c, t) for a, c, t in todo))
    return outcomes


def _classify_or_halt(classifier: CellClassifier | None, exc: BaseException) -> tuple[str, bool]:
    if classifier is None:
        return ("unclassified_error", True)
    return classifier(exc)


def verdict_for_outcome(outcome: CellOutcome) -> Verdict:
    if outcome.result is not None:
        return outcome.result.verdict
    return Verdict.NO_VERDICT
