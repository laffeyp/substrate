# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import enum
from dataclasses import dataclass


class Status(enum.StrEnum):
    """The outcome of one conformance check: PASS, FAIL, DEFERRED (spec-amended "not shippable
    in v1.0" — only check 6's Level-3b clause, A1.1), or SKIPPED (not exercised on this
    invocation, e.g. check 15 under --no-perf). DEFERRED and SKIPPED are deliberately distinct
    so a skip never reads as a ruled deferral."""

    PASS = "PASS"  # noqa: S105 — a verdict word, not a credential
    FAIL = "FAIL"
    # DEFERRED is reserved for a SPEC-AMENDED deferral (check 6's Level-3b clause, A1.1) — a
    # real, ruled "not shippable in v1.0" state. SKIPPED is for a run-time skip (e.g. check 15
    # under --no-perf) — NOT spec-amended, just not exercised on this invocation. Keeping them
    # distinct so a --no-perf skip never reads as the spec-amended deferral (review #5 FIX B).
    DEFERRED = "DEFERRED"
    SKIPPED = "SKIPPED"


@dataclass(frozen=True)
class CheckResult:
    number: int
    name: str
    status: Status
    detail: str


@dataclass(frozen=True)
class ConformanceReport:
    results: tuple[CheckResult, ...]

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.status is Status.PASS)

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if r.status is Status.FAIL)

    @property
    def deferred(self) -> int:
        return sum(1 for r in self.results if r.status is Status.DEFERRED)

    @property
    def skipped(self) -> int:
        return sum(1 for r in self.results if r.status is Status.SKIPPED)

    @property
    def all_non_failing(self) -> bool:
        """True iff no check FAILED (deferred/skipped checks do not fail the gate — but they
        are reported DISTINCTLY; the release-gate caller owns the deferred/skipped policy)."""
        return self.failed == 0
