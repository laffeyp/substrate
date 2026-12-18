# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The assay package: suites of cases and arms, the oracles that grade them, and the report."""

from research.assay.control_check import FAIL, NO_CONTROL, PASS, ControlRanCheck, check_control_ran
from research.assay.oracle import (
    EXTERNAL_GRADER,
    LOG_PROJECTION,
    ExternalGraderOracle,
    LogProjectionOracle,
    Oracle,
    Result,
)
from research.assay.report import ArmReport, Report, build_report, exact_mcnemar_p
from research.assay.run import CaseResult, UsageTotals, run_arm_on_case, run_suite
from research.assay.suite import (
    ABLATION,
    BASELINE,
    FULL,
    PLACEBO,
    Arm,
    Case,
    Suite,
    Topology,
)

__all__ = [
    "Result",
    "Oracle",
    "LogProjectionOracle",
    "ExternalGraderOracle",
    "LOG_PROJECTION",
    "EXTERNAL_GRADER",
    "Case",
    "Arm",
    "Suite",
    "Topology",
    "FULL",
    "ABLATION",
    "BASELINE",
    "PLACEBO",
    "CaseResult",
    "UsageTotals",
    "run_arm_on_case",
    "run_suite",
    "ControlRanCheck",
    "check_control_ran",
    "PASS",
    "FAIL",
    "NO_CONTROL",
    "Report",
    "ArmReport",
    "build_report",
    "exact_mcnemar_p",
]
