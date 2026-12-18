# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that a suite's control arm ran on every case before a report gives any delta."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from research.assay.run import CaseResult
from research.assay.suite import Suite
from substrate import read_record

RUN_FINALISED = "substrate.RunFinalised"
PASS = "pass"  # noqa: S105 — a verdict word, not a credential
FAIL = "fail"
NO_CONTROL = "no-control-ran"


def _has_committed_record(root: str) -> bool:
    try:
        return any(e["kind"] == RUN_FINALISED for e in read_record(Path(root)))
    except Exception:  # noqa: BLE001 - any unreadable/absent record means "did not run"
        return False


@dataclass(frozen=True)
class ControlRanCheck:
    state: str
    detail: str


def check_control_ran(results: Sequence[CaseResult], suite: Suite) -> ControlRanCheck:
    if suite.control_arm is None:
        return ControlRanCheck(PASS, "no control_arm declared — solo-arm suite")
    control = [r for r in results if r.arm == suite.control_arm]
    if not control:
        return ControlRanCheck(
            NO_CONTROL,
            f"control arm '{suite.control_arm}' produced no results — no delta can be reported",
        )
    ran_cases = {r.case_id for r in control}
    expected = {c.case_id for c in suite.cases}
    missing = expected - ran_cases
    if missing:
        return ControlRanCheck(
            FAIL,
            f"control arm ran {len(ran_cases)}/{len(expected)} cases; missing {sorted(missing)}",
        )
    no_record = sorted(r.case_id for r in control if not _has_committed_record(r.root))
    if no_record:
        return ControlRanCheck(
            FAIL,
            f"control arm has no committed record (RunFinalised) for cases {no_record} "
            "— a result without a real run cannot back a delta",
        )
    return ControlRanCheck(
        PASS, f"control arm ran on all {len(expected)} cases (records confirmed)"
    )
