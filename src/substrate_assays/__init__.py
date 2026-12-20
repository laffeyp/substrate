# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The formats of an assay's result files, with the verdicts and the reasons of a failure."""

from .assay_format import (
    CODING_ASSAY_KIND,
    REASON_CONTAINER_CRASHED,
    REASON_DOCKER_ERROR,
    REASON_FIREWALL_VIOLATION,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    SWEBENCH_ASSAY_KIND,
    CellSource,
    ReportFile,
    Verdict,
    classify_reason_string,
    provenance_status,
    read_cases_sidecar,
    read_meta,
    read_report,
    read_rows,
    report_path,
    write_report,
)

__all__ = [
    "CODING_ASSAY_KIND",
    "REASON_CONTAINER_CRASHED",
    "REASON_DOCKER_ERROR",
    "REASON_FIREWALL_VIOLATION",
    "REASON_GIT_ERROR",
    "REASON_HARNESS_ERROR",
    "REASON_RATE_LIMITED",
    "REASON_TIMED_OUT",
    "SWEBENCH_ASSAY_KIND",
    "CellSource",
    "ReportFile",
    "Verdict",
    "classify_reason_string",
    "provenance_status",
    "read_cases_sidecar",
    "read_meta",
    "read_report",
    "read_rows",
    "report_path",
    "write_report",
]
