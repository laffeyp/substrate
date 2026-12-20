---
id: 227
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 227 — a cell is run or graded again in named steps

## scope

`run_suite_with_salvage` holds a function of 80 lines that runs a cell, grades an old record, turns an error into an outcome and reports it. Each becomes a function. The cells run in a `TaskGroup`. What makes an old folder fit to be graded again can be given by the caller, as `bench_coding.py` needs it.

## prerequisites

- 013, 223 (change what the module imports)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/run.py`, as card 013 leaves it
- `research/assay/oracle.py`, as card 223 leaves it
- `research/tests/assay/test_run_suite_with_salvage.py`
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py`
- `research/scripts/bench_coding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `run_arm_on_case`, `run_suite` and `run_suite_with_salvage` take what they take today. `run_suite_with_salvage` takes one argument more, `is_salvageable`, whose default does what it does today: any path that exists.
- `UsageTotals`, `CaseResult`, `CellOutcome` and `PerCellBudget` keep their fields, and every folder of a cell keeps its name.
- A halting cell raises the original error, not a group, with the cause it had.
- `on_outcome` is called once for each cell, one call at a time, also for a cell that halts.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/run.py`

### Edits

1. **`research/assay/run.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs each arm of a suite on each case, grades the record, and collects the per-cell results."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Coroutine, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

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


class _Cell(NamedTuple):
    arm: Arm
    case: Case
    trial: int

    @property
    def name(self) -> str:
        return cell_name(self.arm.name, self.case.case_id, self.trial)


def cell_name(arm: str, case_id: str, trial: int) -> str:
    return f"{arm}__{case_id}__t{trial}"


async def run_suite(suite: Suite, root_dir: Path | str, *, trials: int = 1) -> list[CaseResult]:
    base = Path(root_dir)
    return [
        await run_arm_on_case(
            cell.arm, cell.case, suite.oracle, base / cell.name, trial=cell.trial
        )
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

    wanted = [cell for cell in _cells(suite, trials) if skip is None or not skip(*cell)]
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
    except Exception as error:  # noqa: BLE001 — the cell boundary: any error is classified into the report or halts the sweep
        return _failed_outcome(cell, root, budget, classify, error)
    return CellOutcome(
        *cell,
        source=CellSource.SALVAGE,
        root=str(root),
        result=result,
        usage=_ZERO_USAGE,
        reproduction=project_reproduction_for_selected(record),
        budget=budget,
    )


async def _run_cell(
    cell: _Cell, root: Path, oracle: Oracle, budget: PerCellBudget, classify: CellClassifier
) -> CellOutcome:
    try:
        async with asyncio.timeout(budget.time_s):
            run = await run_arm_on_case(cell.arm, cell.case, oracle, root, trial=cell.trial)
    except Exception as error:  # noqa: BLE001 — the cell boundary: any error is classified into the report or halts the sweep
        return _failed_outcome(cell, root, budget, classify, error)
    return CellOutcome(
        *cell,
        source=CellSource.RUN,
        root=run.root,
        result=run.result,
        usage=run.usage,
        elapsed_ms=run.elapsed_ms,
        reproduction=run.reproduction,
        budget=budget,
    )


def _failed_outcome(
    cell: _Cell, root: Path, budget: PerCellBudget, classify: CellClassifier, error: Exception
) -> CellOutcome:
    reason, is_halting = classify(error)
    return CellOutcome(
        *cell,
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
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/assay/run.py
```

### Content assertions

- `sh -c 'test "$(grep -c "except Exception as" research/assay/run.py)" -eq 2 && ! grep -n "gather" research/assay/run.py'`
- The function takes what it took, and one argument more:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from research.assay.run import run_suite_with_salvage
assert list(inspect.signature(run_suite_with_salvage).parameters) == [
    "suite", "root_dir", "trials", "concurrency", "salvage_dir", "is_salvageable",
    "budget_for_cell", "classify_exception", "on_outcome", "skip"]
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay/run.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_report_reproduction.py research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_assay_swebench_suite.py tests/test_structure.py` returns 0

## observation contract

`test_run_suite_with_salvage.py` runs real Topologies: graded again, timed out, halted, skipped and held to two at a time.

## rules

- 12: the name of a cell's folder is made in one place, where three wrote it; a record is read and graded in one place.
- 14: `settle` says the order, and each way a cell ends has its function.
- 19: the two catches stand at the cell's boundary and say so.
- 20: the group owns the cells. When one halts the sweep the others are cancelled and waited for; `gather` left them running. An old record is now graded in a thread, as a new one is, so a long grade no longer holds up the loop.

## done criteria

No function of the module is longer than `run_suite_with_salvage` itself, which names its steps.

## notes

A `TaskGroup` raises an `ExceptionGroup`. Every caller, and two tests, catch the cell's own error, so `first_failure` gives it back and the function raises it outside the handler, which leaves its cause as it was. The name is public because card 246 prepares the cases of a run with it.

A test of `research/swebench/` reads this file and asks for at least two handlers of `Exception` and none of `BaseException`.

`CaseResult` and `CellOutcome` keep their `@dataclass` until the annotations come out, after pass 6. `_Cell` is a `NamedTuple`, as `Check` of `substrate_testing` is.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
