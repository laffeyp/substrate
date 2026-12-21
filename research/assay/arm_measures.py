# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a report measures of one arm: its cells' verdicts, its rates and its reproductions."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator, Sequence

from research.assay.run import CaseResult
from substrate_assays.assay_format import REASON_HARNESS_ERROR, Verdict

NOT_RUN = "not_run"

_REPRODUCED = "reproduced"
_RESOLVED = "resolved"
_REASON_MARKER = " reason="


class ReproductionAgreement:
    def __init__(
        self, table: dict[str, int] | None, kappa: float | None, rate: float | None
    ) -> None:
        self._table = table
        self._kappa = kappa
        self._rate = rate

    @property
    def table(self) -> dict[str, int] | None:
        return self._table

    @property
    def kappa(self) -> float | None:
        return self._kappa

    @property
    def rate(self) -> float | None:
        return self._rate

    def __iter__(self) -> Iterator[dict[str, int] | float | None]:
        return iter((self.table, self.kappa, self.rate))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, ReproductionAgreement):
            return tuple(self) == tuple(other)
        return tuple(self) == other


class ArmCells:
    def __init__(self, case_ids: Sequence[str], results: Sequence[CaseResult]) -> None:
        trials: defaultdict[str, list[CaseResult]] = defaultdict(list)
        for result in results:
            trials[result.case_id].append(result)
        self.case_ids = tuple(case_ids)
        self.results = tuple(results)
        self._trials = {case_id: tuple(trials[case_id]) for case_id in case_ids}
        self._verdicts = {case_id: _cell_verdict(self._trials[case_id]) for case_id in case_ids}

    def passed(self, case_id: str) -> bool | None:
        verdict = self._verdicts[case_id]
        return verdict == Verdict.PASS if verdict in (Verdict.PASS, Verdict.FAIL) else None

    @property
    def graded(self) -> list[bool]:
        answers = [self.passed(case_id) for case_id in self.case_ids]
        return [answer for answer in answers if answer is not None]

    @property
    def verdict_counts(self) -> dict[str, int]:
        return dict(Counter(self._verdicts[case_id] for case_id in self.case_ids))

    @property
    def reason_counts(self) -> dict[str, int]:
        return dict(
            Counter(
                _failure_reason(trial)
                for case_id in self.case_ids
                for trial in self._trials[case_id]
                if trial.result.verdict is Verdict.NO_VERDICT
            )
        )

    @property
    def pass_at_1(self) -> float:
        if not self.results:
            return 0.0
        return sum(result.result.passed for result in self.results) / len(self.results)

    @property
    def mean_recall(self) -> float | None:
        return _mean(
            [
                result.result.recall_at_k
                for result in self.results
                if result.result.recall_at_k is not None
            ]
        )

    @property
    def full_recall_rate(self) -> float | None:
        return _mean(
            [
                result.result.full_recall_at_k
                for result in self.results
                if result.result.full_recall_at_k is not None
            ]
        )

    def does_meet_floor(self, floor: float) -> bool:
        return len(self.graded) / len(self.case_ids) >= floor

    def trial_passes(self) -> dict[str, list[bool]]:
        return {
            case_id: [
                trial.result.passed for trial in sorted(trials, key=lambda trial: trial.trial)
            ]
            for case_id, trials in self._trials.items()
            if trials
        }


def _cell_verdict(trials: Sequence[CaseResult]) -> str:
    if not trials:
        return NOT_RUN
    if any(trial.result.verdict is Verdict.NO_VERDICT for trial in trials):
        return Verdict.NO_VERDICT.value
    if all(trial.result.passed for trial in trials):
        return Verdict.PASS.value
    return Verdict.FAIL.value


def _failure_reason(trial: CaseResult) -> str:
    if trial.result.reason:
        return trial.result.reason
    _, marker, told = trial.result.detail.rpartition(_REASON_MARKER)
    return (told.strip() if marker else "") or REASON_HARNESS_ERROR


def _mean(values: Sequence[float]) -> float | None:
    return sum(values) / len(values) if values else None


def repro_aggregate(results: Sequence[CaseResult]) -> ReproductionAgreement:
    counts = Counter((result.reproduction, result.result.passed) for result in results)
    both = counts[_RESOLVED, True]
    resolved_only = counts[_RESOLVED, False]
    passed_only = counts[_REPRODUCED, True]
    neither = counts[_REPRODUCED, False]
    total = both + resolved_only + passed_only + neither
    if total == 0:
        return ReproductionAgreement(None, None, None)
    table = {
        "resolved_and_passed": both,
        "resolved_and_failed": resolved_only,
        "reproduced_and_passed": passed_only,
        "reproduced_and_failed": neither,
    }
    rate = (both + neither) / total
    by_chance = (
        (both + resolved_only) * (both + passed_only)
        + (passed_only + neither) * (resolved_only + neither)
    ) / (total * total)
    if abs(1.0 - by_chance) < 1e-12:
        return ReproductionAgreement(table, None, rate)
    return ReproductionAgreement(table, (rate - by_chance) / (1.0 - by_chance), rate)
