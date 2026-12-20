# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines a conformance check's name and number, its result, and the report of a whole run."""

from __future__ import annotations

import enum
from dataclasses import dataclass


class Status(enum.StrEnum):
    PASS = "PASS"  # noqa: S105 — a verdict word, not a credential
    FAIL = "FAIL"
    DEFERRED = "DEFERRED"
    SKIPPED = "SKIPPED"


@dataclass(frozen=True)
class CheckResult:
    number: int
    name: str
    status: Status
    detail: str


class Check:
    def __init__(self, number: int, name: str) -> None:
        self._number = number
        self._name = name

    @property
    def number(self) -> int:
        return self._number

    @property
    def name(self) -> str:
        return self._name

    def passed(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.PASS, detail)

    def failed(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.FAIL, detail)

    def deferred(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.DEFERRED, detail)

    def skipped(self, detail: str) -> CheckResult:
        return CheckResult(self.number, self.name, Status.SKIPPED, detail)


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
        return self.failed == 0
