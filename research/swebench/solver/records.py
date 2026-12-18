# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench solver's record types, with the shared best-of-N records re-exported."""

from __future__ import annotations

import enum

from msgspec import Struct

from substrate.topologies.best_of_n.contracts import (
    Candidate,
    Draft,
    Exhausted,
    Solved,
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
    "ReproductionTest",
    "Reproduction",
    "TestResults",
    "SelectedPatch",
    "RepairOutcome",
    "RepairSummary",
    "GradeResult",
]


class SuspectFiles(Struct, frozen=True):
    files: tuple[str, ...]


class SuspectElements(Struct, frozen=True):
    file: str
    elements: tuple[str, ...]


class EditLocations(Struct, frozen=True):
    targets: tuple[str, ...]


class AppliedPatch(Struct, frozen=True):
    round: int
    slot: int
    model_patch: str
    creates_file: bool


class ReproductionTest(Struct, frozen=True):
    code: str


class Reproduction(enum.StrEnum):
    REPRODUCED = "reproduced"
    RESOLVED = "resolved"
    OTHER = "other"


class TestResults(Struct, frozen=True):
    slot: int
    regression_passed: bool
    reproduction: Reproduction
    summary: str


class SelectedPatch(Struct, frozen=True):
    slot: int
    model_patch: str
    reason: str


class RepairOutcome(enum.StrEnum):
    SELECTED = "selected"
    NO_LOCALIZATION = "no_localization"
    NO_APPLICABLE_EDIT = "no_applicable_edit"


class RepairSummary(Struct, frozen=True):
    outcome: RepairOutcome
    localized: int
    drafted: int
    applied: int
    selected_slot: int


class GradeResult(Struct, frozen=True):
    instance_id: str
    verdict: str
    reason: str
