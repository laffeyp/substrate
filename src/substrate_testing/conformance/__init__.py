# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exports the runner of the 17 release-gate checks and the types of its report."""

from .report import run_conformance
from .result import CheckResult, ConformanceReport, Status

__all__ = ["CheckResult", "ConformanceReport", "Status", "run_conformance"]
