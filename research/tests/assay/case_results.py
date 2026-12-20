# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds case results, a suite and a finished record for the tests of the assay report."""

from __future__ import annotations

from pathlib import Path

from msgspec import Struct

from research.assay.oracle import EXTERNAL_GRADER, LogProjectionOracle, Result
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import FULL, Arm, Case, Suite
from substrate import Initial, Producer, Topology, quiescence
from substrate_assays.assay_format import Verdict

NO_USAGE = UsageTotals(
    prompt_tokens=0, completion_tokens=0, inference_ms=0, model_calls=0, estimated=False
)


class _Rested(Struct, frozen=True):
    pass


async def _rest(_given):
    yield _Rested()


async def finished_run(root: Path) -> str:
    resting = Producer(_rest, (_Rested,))
    topology = Topology(
        producers=(resting,), initial=(Initial(resting, None),), termination=quiescence()
    )
    await topology.run(root)
    return str(root)


def case_result(
    verdict: Verdict,
    *,
    arm: str = "solver",
    case_id: str = "c0",
    trial: int = 0,
    reproduction: str = "",
    usage: UsageTotals = NO_USAGE,
    recall_at_k: float | None = None,
    full_recall_at_k: bool | None = None,
    root: str = "",
) -> CaseResult:
    return CaseResult(
        arm=arm,
        role=FULL,
        case_id=case_id,
        trial=trial,
        result=Result(
            verdict=verdict,
            score=1.0 if verdict is Verdict.PASS else 0.0,
            metric="resolved",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
            recall_at_k=recall_at_k,
            full_recall_at_k=full_recall_at_k,
        ),
        usage=usage,
        elapsed_ms=0,
        root=root,
        reproduction=reproduction,
    )


def _not_run(_case: Case) -> Topology:
    raise NotImplementedError("the arms of a reported suite are not run")


def reported_suite(*arms: str, control: str, n_cases: int = 1) -> Suite:
    return Suite(
        name="s",
        version="0.1",
        cases=tuple(Case(case_id=f"c{i}", payload={}, ground_truth=None) for i in range(n_cases)),
        arms=tuple(Arm(name=name, build=_not_run) for name in arms),
        oracle=LogProjectionOracle(extract=len),
        control_arm=control,
        primary_metric="resolved",
        null_rule="",
    )
