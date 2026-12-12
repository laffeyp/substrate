# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""swebench_solver — a vanilla non-agentic SWE-bench solver as a Substrate topology.

Design: `docs/swebench/swebench-solver-design.md`. Two plain phases, no tool use: LOCALIZE (issue +
repo -> suspect files -> edit locations) -> REPAIR (best-of-N SEARCH/REPLACE, apply to a clone,
git diff -> candidate patch, with the best-of-N and correction loop of `agents/patterns`). Graded by
the oracle in `research/swebench/oracles.py`.

Built sprint-by-sprint under SDD (process/sprints/+). The record vocabulary is locked in
`process/signals/swebench-solver-vocabulary.md`; the SEARCH/REPLACE applier (the measurement-critical
component) is `applier.py`.
"""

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
