# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench solver's record types, re-exported from `records.py`."""

from __future__ import annotations

from research.swebench.solver.records import (
    AppliedPatch,
    Candidate,
    Draft,
    EditLocations,
    Exhausted,
    Reproduction,
    SelectedPatch,
    Solved,
    SuspectElements,
    SuspectFiles,
    TestResults,
    Verdict,
)

__all__ = [
    "Draft",
    "Candidate",
    "Verdict",
    "Solved",
    "Exhausted",
    "SuspectFiles",
    "SuspectElements",
    "EditLocations",
    "AppliedPatch",
    "Reproduction",
    "TestResults",
    "SelectedPatch",
]
