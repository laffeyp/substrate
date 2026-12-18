# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The oracles that grade one run against a case's ground truth, from its record or a grader."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Any, Protocol, runtime_checkable

from msgspec import Struct

from substrate.evaluation.assay_format import Verdict

Envelope = Mapping[str, Any]
Record = Iterable[Envelope]

LOG_PROJECTION = "log-projection"
EXTERNAL_GRADER = "external-grader"


class Result(Struct, frozen=True):
    score: float
    metric: str
    oracle_class: str
    replayable: bool
    verdict: Verdict = Verdict.NO_VERDICT
    detail: str = ""
    reason: str = ""
    grader_error_band: float | None = None
    recall_at_k: float | None = None
    full_recall_at_k: bool | None = None

    @property
    def passed(self) -> bool:
        return self.verdict is Verdict.PASS


@runtime_checkable
class Oracle(Protocol):
    def grade(self, record: Record, ground_truth: Any) -> Result: ...


class LogProjectionOracle:
    def __init__(
        self,
        *,
        extract: Callable[[list[Envelope]], Any],
        metric: str = "match",
        compare: Callable[[Any, Any], bool] | None = None,
    ) -> None:
        self._extract = extract
        self._metric = metric
        self._compare: Callable[[Any, Any], bool] = compare or (
            lambda observed, target: bool(observed == target)
        )

    def grade(self, record: Record, ground_truth: Any) -> Result:
        envelopes = list(record)
        observed = self._extract(envelopes)
        passed = self._compare(observed, ground_truth)
        return Result(
            verdict=Verdict.PASS if passed else Verdict.FAIL,
            score=1.0 if passed else 0.0,
            metric=self._metric,
            oracle_class=LOG_PROJECTION,
            replayable=True,
            detail=f"observed={observed!r} target={ground_truth!r}",
        )


class ExternalGraderOracle:
    def __init__(
        self,
        *,
        grader: Callable[[list[Envelope], Any], tuple[bool, str]],
        metric: str,
    ) -> None:
        self._grader = grader
        self._metric = metric

    def grade(self, record: Record, ground_truth: Any) -> Result:
        envelopes = list(record)
        passed, detail = self._grader(envelopes, ground_truth)
        return Result(
            verdict=Verdict.PASS if passed else Verdict.FAIL,
            score=1.0 if passed else 0.0,
            metric=self._metric,
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
            detail=detail,
        )
