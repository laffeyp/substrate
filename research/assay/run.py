# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The control plane — run each Arm on each Case, grade, collect (Sprint 4 execution).

Each Arm is a normal top-level run at its OWN minted root — not a meta-topology — and the Oracle
reads the resulting record. `embedded_substrate` is for a topology that embeds a sub-substrate; the
harness does not need it. NB: the design doc contradicts itself here — §A1 sketches
arms-via-embedded_substrate with two records, §A5 argues no outer topology. This implementation
takes the plain-Runtime path as the simpler one; the choice is deferred to open-decision §8.3. Do
not cite the design as cleanly mandating either form.

Two TIME axes, kept distinct because conflating them inverts the concurrency benefit: the REAL
elapsed wall-clock of each run (timed around `Runtime.run` — this is where N concurrent Producers
show up as a DROP), and the SUM of per-call inference latencies (a work measure that OVERCOUNTS when
calls overlap, so it must never be read as latency). Tokens and both times are measurements, not a
cost (there is no money here).

Sprint 199 (roadmap v2 S7a) — the assay layer's generic per-cell orchestrator:
`run_suite_with_salvage` runs a Suite over its (arm, case, trial) triples with concurrency,
per-cell wall-clock (`PerCellBudget`), a salvage short-circuit that regrades a finished record
without new model calls, and typed exception classification. The runner writes the JSONL rows via
an `on_outcome` callback — the loop does not own disk. Sprint 199b then rewrites the confirmatory
runner around `run_suite_with_salvage`, cutting it from 1045 lines to ~350.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from msgspec import Struct

from research.assay.oracle import Oracle, Result
from research.assay.suite import Arm, Case, Suite
from substrate import Runtime, read_record
from substrate.evaluation.assay_format import CellSource, Verdict


class UsageTotals(Struct, frozen=True):
    prompt_tokens: int
    completion_tokens: int
    inference_ms: int
    model_calls: int
    estimated: bool


def _sum_usage(record: Sequence[Mapping[str, Any]]) -> UsageTotals:
    usages = [e["payload"] for e in record if e["kind"] == "ModelUsage"]
    return UsageTotals(
        prompt_tokens=sum(int(u["prompt_tokens"]) for u in usages),
        completion_tokens=sum(int(u["completion_tokens"]) for u in usages),
        inference_ms=sum(int(u["wall_ms"]) for u in usages),
        model_calls=len(usages),
        estimated=any(bool(u.get("estimated", False)) for u in usages),
    )


def project_reproduction_for_selected(record: Sequence[Mapping[str, Any]]) -> str:
    selected = [e["payload"] for e in record if e["kind"] == "SelectedPatch"]
    if not selected:
        return ""
    slot = int(selected[-1].get("slot", -1))
    matching = [
        e["payload"]
        for e in record
        if e["kind"] == "TestResults" and int(e["payload"].get("slot", -2)) == slot
    ]
    if not matching:
        return ""
    return str(matching[-1].get("reproduction", ""))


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
    record: list[Mapping[str, Any]] = list(read_record(root))
    result = await asyncio.to_thread(oracle.grade, record, case.ground_truth)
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


async def run_suite(suite: Suite, root_dir: Path | str, *, trials: int = 1) -> list[CaseResult]:
    base = Path(root_dir)
    results: list[CaseResult] = []
    for arm in suite.arms:
        for case in suite.cases:
            for t in range(trials):
                root = base / f"{arm.name}__{case.case_id}__t{t}"
                results.append(await run_arm_on_case(arm, case, suite.oracle, root, trial=t))
    return results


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
                    events: list[Mapping[str, Any]] = list(read_record(salv))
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
