# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench Oracles: grading a coding run from its record, by the harness or by its events."""

import hashlib
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from research.assay.oracle import EXTERNAL_GRADER, LOG_PROJECTION, ExternalGraderOracle, Result
from research.swebench.harness import HarnessOutcome, run_swebench_one, timeout_for_instance
from research.swebench.predictions import DEFAULT_MODEL_NAME, read_resolved
from substrate.evaluation.assay_format import REASON_HARNESS_ERROR, Verdict, classify_reason_string

PRODUCER_FAILED = "substrate.ProducerFailed"

_LITE_GRADER_ERROR_BAND = 0.078


def swebench_oracle(
    *, report_dir: Path | str, run_id: str, model_name: str = DEFAULT_MODEL_NAME
) -> ExternalGraderOracle:

    def grader(_record: list[Mapping[str, Any]], ground_truth: Any) -> tuple[bool, str]:
        instance_id = str(ground_truth)
        try:
            resolved = read_resolved(report_dir, run_id, model_name, instance_id)
        except FileNotFoundError:
            return (False, f"no swebench report for {instance_id} (harness produced none)")
        return (resolved, f"swebench resolved={resolved} for {instance_id}")

    return ExternalGraderOracle(grader=grader, metric="resolved")


def model_patch_from_record(record: Sequence[Mapping[str, Any]]) -> str:
    patches = [e["payload"]["model_patch"] for e in record if e.get("kind") == "SelectedPatch"]
    return str(patches[-1]) if patches else ""


def suspect_files_from_record(record: Sequence[Mapping[str, Any]]) -> tuple[str, ...]:
    suspects = [e["payload"] for e in record if e.get("kind") == "SuspectFiles"]
    if not suspects:
        return ()
    return tuple(suspects[-1].get("files", ()))


def _recall_metrics(
    suspect_files: Sequence[str], gold_patch: str
) -> tuple[float | None, bool | None]:
    gold = {
        ln[6:] for ln in gold_patch.splitlines() if ln.startswith("+++ b/") and ln[6:] != "dev/null"
    }
    if not gold:
        return (None, None)
    suspect_set = set(suspect_files)
    hits = len(gold & suspect_set)
    return (hits / len(gold), gold.issubset(suspect_set))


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
        self._report_root = report_root
        self._dataset_name = dataset_name
        self._model_name = model_name
        self._grade_override = grade
        self._grader_error_band = grader_error_band
        self._namespace = namespace

    def _default_grade(self, instance_id: str, model_patch: str) -> HarnessOutcome:
        h = hashlib.sha1(
            f"{self._model_name}:{model_patch}".encode(), usedforsecurity=False
        ).hexdigest()[:10]
        run_id = f"assay-{instance_id}-{h}"
        return run_swebench_one(
            instance_id,
            model_patch,
            dataset_name=self._dataset_name,
            model_name=self._model_name,
            run_id=run_id,
            report_dir=Path(self._report_root) / instance_id,
            timeout_seconds=timeout_for_instance(instance_id),
            namespace=self._namespace,
        )

    def grade(self, record: Any, ground_truth: Any) -> Result:
        events = list(record) if not isinstance(record, list) else record
        instance_id = (
            str(ground_truth["instance_id"])
            if isinstance(ground_truth, Mapping)
            else str(ground_truth)
        )
        suspects = suspect_files_from_record(events)
        gold_patch = str(ground_truth.get("patch", "")) if isinstance(ground_truth, Mapping) else ""
        recall, full_recall = _recall_metrics(suspects, gold_patch)

        patch = model_patch_from_record(events)
        if not patch.strip():
            return Result(
                verdict=Verdict.FAIL,
                score=0.0,
                metric="resolved",
                oracle_class=EXTERNAL_GRADER,
                replayable=False,
                detail=f"no model_patch on the record for {instance_id} (the Arm produced none)",
                grader_error_band=self._grader_error_band,
                recall_at_k=recall,
                full_recall_at_k=full_recall,
            )
        if isinstance(ground_truth, Mapping) and ground_truth.get("test_patch"):
            from research.swebench.workspace import filter_diff, graded_test_files

            patch = filter_diff(
                patch, drop_files=frozenset(graded_test_files(str(ground_truth["test_patch"])))
            )
            if not patch.strip():
                return Result(
                    verdict=Verdict.FAIL,
                    score=0.0,
                    metric="resolved",
                    oracle_class=EXTERNAL_GRADER,
                    replayable=False,
                    detail=f"patch empty after dropping graded-test edits for {instance_id}",
                    grader_error_band=self._grader_error_band,
                    recall_at_k=recall,
                    full_recall_at_k=full_recall,
                )
        if self._grade_override is not None:
            raw = self._grade_override(instance_id, patch)
            outcome = (
                raw
                if isinstance(raw, HarnessOutcome)
                else HarnessOutcome(
                    verdict=Verdict.PASS if raw else Verdict.FAIL,
                    reason="",
                    detail=f"override resolved={raw}",
                )
            )
        else:
            outcome = self._default_grade(instance_id, patch)
        return Result(
            verdict=outcome.verdict,
            score=1.0 if outcome.verdict is Verdict.PASS else 0.0,
            metric="resolved",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
            detail=f"{outcome.detail} ({len(patch)}b patch)",
            reason=outcome.reason,
            grader_error_band=self._grader_error_band,
            recall_at_k=recall,
            full_recall_at_k=full_recall,
        )


class SwebenchLogProjectionOracle:
    _ESSENTIAL_PRODUCER_KINDS = frozenset({"solve", "grader"})

    def __init__(
        self,
        *,
        grader_error_band: float | None = _LITE_GRADER_ERROR_BAND,
    ) -> None:
        self._grader_error_band = grader_error_band

    def grade(self, record: Any, ground_truth: Any) -> Result:
        events = list(record) if not isinstance(record, list) else record
        instance_id = (
            str(ground_truth["instance_id"])
            if isinstance(ground_truth, Mapping)
            else str(ground_truth)
        )
        suspects = suspect_files_from_record(events)
        gold_patch = str(ground_truth.get("patch", "")) if isinstance(ground_truth, Mapping) else ""
        recall, full_recall = _recall_metrics(suspects, gold_patch)

        grades = [e["payload"] for e in events if e["kind"] == "GradeResult"]
        if not grades:
            producer_failures = [
                e["payload"]
                for e in events
                if e["kind"] == PRODUCER_FAILED
                and e["payload"].get("producer", {}).get("kind") in self._ESSENTIAL_PRODUCER_KINDS
            ]
            if producer_failures:
                last = producer_failures[-1]
                error_str = str(last.get("error", ""))
                reason = classify_reason_string(error_str)
                producer_kind = str(last.get("producer", {}).get("kind", ""))
                return Result(
                    verdict=Verdict.NO_VERDICT,
                    score=0.0,
                    metric="resolved",
                    oracle_class=LOG_PROJECTION,
                    replayable=True,
                    detail=(
                        f"essential producer {producer_kind!r} failed for {instance_id}: "
                        f"{error_str[:200]}"
                    ),
                    reason=reason,
                    grader_error_band=self._grader_error_band,
                    recall_at_k=recall,
                    full_recall_at_k=full_recall,
                )
            return Result(
                verdict=Verdict.FAIL,
                score=0.0,
                metric="resolved",
                oracle_class=LOG_PROJECTION,
                replayable=True,
                detail=(
                    f"no GradeResult on record for {instance_id} — topology never emitted a "
                    "grade (Exhausted or no SelectedPatch path)"
                ),
                grader_error_band=self._grader_error_band,
                recall_at_k=recall,
                full_recall_at_k=full_recall,
            )
        gr = grades[-1]
        wire_verdict = str(gr.get("verdict", ""))
        wire_reason = str(gr.get("reason", ""))
        verdict_map = {"pass": Verdict.PASS, "fail": Verdict.FAIL, "no_verdict": Verdict.NO_VERDICT}
        verdict = verdict_map.get(wire_verdict, Verdict.NO_VERDICT)
        return Result(
            verdict=verdict,
            score=1.0 if verdict is Verdict.PASS else 0.0,
            metric="resolved",
            oracle_class=LOG_PROJECTION,
            replayable=True,
            detail=(
                f"grade verdict={wire_verdict}"
                + (f" reason={wire_reason}" if wire_reason else "")
                + f" for {instance_id}"
            ),
            reason=wire_reason,
            grader_error_band=self._grader_error_band,
            recall_at_k=recall,
            full_recall_at_k=full_recall,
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


class SwebenchExtractOnlyOracle:
    def __init__(
        self,
        *,
        grader_error_band: float | None = _LITE_GRADER_ERROR_BAND,
    ) -> None:
        self._grader_error_band = grader_error_band

    def grade(self, record: Any, ground_truth: Any) -> Result:
        events = list(record) if not isinstance(record, list) else record
        instance_id = (
            str(ground_truth["instance_id"])
            if isinstance(ground_truth, Mapping)
            else str(ground_truth)
        )
        suspects = suspect_files_from_record(events)
        gold_patch = str(ground_truth.get("patch", "")) if isinstance(ground_truth, Mapping) else ""
        recall, full_recall = _recall_metrics(suspects, gold_patch)

        patch = model_patch_from_record(events)
        if not patch.strip():
            return Result(
                verdict=Verdict.FAIL,
                score=0.0,
                metric="resolved",
                oracle_class=EXTERNAL_GRADER,
                replayable=False,
                detail=f"no model_patch on the record for {instance_id} (the Arm produced none)",
                grader_error_band=self._grader_error_band,
                recall_at_k=recall,
                full_recall_at_k=full_recall,
            )
        if isinstance(ground_truth, Mapping) and ground_truth.get("test_patch"):
            from research.swebench.workspace import filter_diff, graded_test_files

            patch = filter_diff(
                patch, drop_files=frozenset(graded_test_files(str(ground_truth["test_patch"])))
            )
            if not patch.strip():
                return Result(
                    verdict=Verdict.FAIL,
                    score=0.0,
                    metric="resolved",
                    oracle_class=EXTERNAL_GRADER,
                    replayable=False,
                    detail=f"patch empty after dropping graded-test edits for {instance_id}",
                    grader_error_band=self._grader_error_band,
                    recall_at_k=recall,
                    full_recall_at_k=full_recall,
                )
        return Result(
            verdict=Verdict.NO_VERDICT,
            score=0.0,
            metric="resolved",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
            reason=REASON_HARNESS_ERROR,
            detail=f"deferred: patch={len(patch)}b for {instance_id}",
            grader_error_band=self._grader_error_band,
            recall_at_k=recall,
            full_recall_at_k=full_recall,
        )


__all__ = [
    "SwebenchRecordOracle",
    "SwebenchExtractOnlyOracle",
    "swebench_oracle",
    "model_patch_from_record",
    "suspect_files_from_record",
    "swebench_record_oracle",
]
