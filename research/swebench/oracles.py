# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench Oracles: grading a coding run from its record, by the harness or by its events."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from msgspec import convert

from research.assay.oracle import (
    EXTERNAL_GRADER,
    LOG_PROJECTION,
    ExternalGraderOracle,
    Record,
    Result,
)
from research.swebench.harness import (
    HarnessOutcome,
    assay_run_id,
    run_swebench_one,
    timeout_for_instance,
)
from research.swebench.predictions import DEFAULT_MODEL_NAME, read_resolved
from research.swebench.solver.localize import full_recall_at_k, recall_at_k
from research.swebench.solver.records import GradeResult, SelectedPatch, SuspectFiles
from research.swebench.utils import added_files, instance_id_of
from research.swebench.workspace import without_graded_tests
from substrate.event.kinds import PRODUCER_FAILED
from substrate_assays.assay_format import REASON_HARNESS_ERROR, Verdict, classify_reason_string

_METRIC = "resolved"
_LITE_GRADER_ERROR_BAND = 0.078
_ESSENTIAL_PRODUCERS = frozenset({"solve", "grader"})


def swebench_oracle(
    *, report_dir: Path | str, run_id: str, model_name: str = DEFAULT_MODEL_NAME
) -> ExternalGraderOracle:
    def grader(_record: list[Mapping[str, Any]], ground_truth: object) -> tuple[bool, str]:
        instance_id = str(ground_truth)
        try:
            resolved = read_resolved(report_dir, run_id, model_name, instance_id)
        except FileNotFoundError:
            return (False, f"no swebench report for {instance_id} (harness produced none)")
        return (resolved, f"swebench resolved={resolved} for {instance_id}")

    return ExternalGraderOracle(grader=grader, metric=_METRIC)


def model_patch_from_record(record: Sequence[Mapping[str, Any]]) -> str:
    patches = _payloads(record, SelectedPatch.__name__)
    return str(patches[-1]["model_patch"]) if patches else ""


def suspect_files_from_record(record: Sequence[Mapping[str, Any]]) -> tuple[str, ...]:
    suspects = _payloads(record, SuspectFiles.__name__)
    return tuple(suspects[-1].get("files", ())) if suspects else ()


def _payloads(record: Sequence[Mapping[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [event["payload"] for event in record if event.get("kind") == kind]


class _GradedCell:
    def __init__(
        self,
        record: Record,
        ground_truth: object,
        *,
        oracle_class: str,
        grader_error_band: float | None,
    ) -> None:
        self.events = list(record)
        self.instance_id = instance_id_of(ground_truth)
        self._truth = ground_truth if isinstance(ground_truth, Mapping) else {}
        self._oracle_class = oracle_class
        self._grader_error_band = grader_error_band

    def patch(self) -> str:
        recorded = model_patch_from_record(self.events)
        test_patch = self._truth.get("test_patch")
        return without_graded_tests(recorded, str(test_patch)) if test_patch else recorded

    def without_patch(self) -> Result:
        if model_patch_from_record(self.events).strip():
            detail = f"patch empty after dropping graded-test edits for {self.instance_id}"
        else:
            detail = f"no model_patch on the record for {self.instance_id} (the Arm produced none)"
        return self.result(Verdict.FAIL, detail)

    def result(self, verdict: Verdict, detail: str, reason: str = "") -> Result:
        suspects = suspect_files_from_record(self.events)
        gold = added_files(str(self._truth.get("patch", "")))
        return Result(
            verdict=verdict,
            score=1.0 if verdict is Verdict.PASS else 0.0,
            metric=_METRIC,
            oracle_class=self._oracle_class,
            replayable=self._oracle_class == LOG_PROJECTION,
            detail=detail,
            reason=reason,
            grader_error_band=self._grader_error_band,
            recall_at_k=recall_at_k(suspects, gold) if gold else None,
            full_recall_at_k=full_recall_at_k(suspects, gold) if gold else None,
        )


class SwebenchRecordOracle:
    def __init__(
        self,
        *,
        report_root: Path | str,
        dataset_name: str,
        model_name: str = DEFAULT_MODEL_NAME,
        grade: Callable[[str, str], bool | HarnessOutcome] | None = None,
        grader_error_band: float | None = _LITE_GRADER_ERROR_BAND,
        namespace: str = "swebench",
    ) -> None:
        self._report_root = Path(report_root)
        self._dataset_name = dataset_name
        self._model_name = model_name
        self._grade_patch = grade or self._grade_by_harness
        self._grader_error_band = grader_error_band
        self._namespace = namespace

    def grade(self, record: Record, ground_truth: object) -> Result:
        cell = _GradedCell(
            record,
            ground_truth,
            oracle_class=EXTERNAL_GRADER,
            grader_error_band=self._grader_error_band,
        )
        patch = cell.patch()
        if not patch.strip():
            return cell.without_patch()
        outcome = _outcome_of(self._grade_patch(cell.instance_id, patch))
        detail = f"{outcome.detail} ({len(patch)}b patch)"
        return cell.result(outcome.verdict, detail, outcome.reason)

    def _grade_by_harness(self, instance_id: str, model_patch: str) -> HarnessOutcome:
        return run_swebench_one(
            instance_id,
            model_patch,
            dataset_name=self._dataset_name,
            model_name=self._model_name,
            run_id=assay_run_id(instance_id, model_patch, model_name=self._model_name),
            report_dir=self._report_root / instance_id,
            timeout_seconds=timeout_for_instance(instance_id),
            namespace=self._namespace,
        )


def _outcome_of(graded: object) -> HarnessOutcome:
    if isinstance(graded, HarnessOutcome):
        return graded
    verdict = Verdict.PASS if graded else Verdict.FAIL
    return HarnessOutcome(verdict=verdict, detail=f"override resolved={graded}")


class SwebenchExtractOnlyOracle:
    def __init__(self, *, grader_error_band: float | None = _LITE_GRADER_ERROR_BAND) -> None:
        self._grader_error_band = grader_error_band

    def grade(self, record: Record, ground_truth: object) -> Result:
        cell = _GradedCell(
            record,
            ground_truth,
            oracle_class=EXTERNAL_GRADER,
            grader_error_band=self._grader_error_band,
        )
        patch = cell.patch()
        if not patch.strip():
            return cell.without_patch()
        detail = f"deferred: patch={len(patch)}b for {cell.instance_id}"
        return cell.result(Verdict.NO_VERDICT, detail, REASON_HARNESS_ERROR)


class SwebenchLogProjectionOracle:
    def __init__(self, *, grader_error_band: float | None = _LITE_GRADER_ERROR_BAND) -> None:
        self._grader_error_band = grader_error_band

    def grade(self, record: Record, ground_truth: object) -> Result:
        cell = _GradedCell(
            record,
            ground_truth,
            oracle_class=LOG_PROJECTION,
            grader_error_band=self._grader_error_band,
        )
        grades = _payloads(cell.events, GradeResult.__name__)
        return _recorded_grade(cell, grades[-1]) if grades else _ungraded(cell)


def _recorded_grade(cell: _GradedCell, payload: dict[str, Any]) -> Result:
    grade = convert(payload, GradeResult)
    verdict = Verdict(grade.verdict) if grade.verdict in Verdict else Verdict.NO_VERDICT
    reason = f" reason={grade.reason}" if grade.reason else ""
    detail = f"grade verdict={grade.verdict}{reason} for {cell.instance_id}"
    return cell.result(verdict, detail, grade.reason)


def _ungraded(cell: _GradedCell) -> Result:
    failures = [
        failure
        for failure in _payloads(cell.events, PRODUCER_FAILED)
        if failure.get("producer", {}).get("kind") in _ESSENTIAL_PRODUCERS
    ]
    if not failures:
        return cell.result(
            Verdict.FAIL,
            f"no GradeResult on record for {cell.instance_id} — topology never emitted a "
            "grade (Exhausted or no SelectedPatch path)",
        )
    error = str(failures[-1].get("error", ""))
    producer = failures[-1]["producer"]["kind"]
    return cell.result(
        Verdict.NO_VERDICT,
        f"essential producer {producer!r} failed for {cell.instance_id}: {error[:200]}",
        classify_reason_string(error),
    )


def swebench_log_projection_oracle(
    grader_error_band: float | None = _LITE_GRADER_ERROR_BAND,
) -> SwebenchLogProjectionOracle:
    return SwebenchLogProjectionOracle(grader_error_band=grader_error_band)


def swebench_record_oracle(
    *,
    report_root: Path | str,
    dataset_name: str,
    model_name: str = DEFAULT_MODEL_NAME,
    grade: Callable[[str, str], bool | HarnessOutcome] | None = None,
    grader_error_band: float | None = _LITE_GRADER_ERROR_BAND,
) -> SwebenchRecordOracle:
    return SwebenchRecordOracle(
        report_root=report_root,
        dataset_name=dataset_name,
        model_name=model_name,
        grade=grade,
        grader_error_band=grader_error_band,
    )


__all__ = [
    "PRODUCER_FAILED",
    "SwebenchRecordOracle",
    "SwebenchExtractOnlyOracle",
    "SwebenchLogProjectionOracle",
    "swebench_log_projection_oracle",
    "swebench_oracle",
    "model_patch_from_record",
    "suspect_files_from_record",
    "swebench_record_oracle",
]
