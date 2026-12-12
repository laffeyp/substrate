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
from substrate.assay_format import REASON_HARNESS_ERROR, Verdict, classify_reason_string

PRODUCER_FAILED = "substrate.ProducerFailed"

# Default grader_error_band for SWE-bench Lite (Xia & Chen 2025, arxiv 2503.15223). Rides on every
# SWE-bench Result so headline numbers can honestly report `resolved ± band × resolved`. Verified
# splits are ~0.02; SWE-bench-Live has no published residual.
_LITE_GRADER_ERROR_BAND = 0.078


def swebench_oracle(
    *, report_dir: Path | str, run_id: str, model_name: str = DEFAULT_MODEL_NAME
) -> ExternalGraderOracle:
    """An external-grader Oracle grading a coding run against SWE-bench: it reads the per-instance
    `resolved` from the harness report. The harness grades a BATCH (run_swebench over all instances)
    BEFORE this Oracle reads one instance's verdict — so a SWE-bench assay runs the batch harness, then
    the control plane reads each Case's verdict through this Oracle. `ground_truth` is the instance_id.
    A missing report (the harness produced none for that instance) grades as not-resolved with a note,
    never a crash. The grade is run-and-observe (replayable=False)."""

    def grader(_record: list[Mapping[str, Any]], ground_truth: Any) -> tuple[bool, str]:
        instance_id = str(ground_truth)
        try:
            resolved = read_resolved(report_dir, run_id, model_name, instance_id)
        except FileNotFoundError:
            return (False, f"no swebench report for {instance_id} (harness produced none)")
        return (resolved, f"swebench resolved={resolved} for {instance_id}")

    return ExternalGraderOracle(grader=grader, metric="resolved")


def model_patch_from_record(record: Sequence[Mapping[str, Any]]) -> str:
    """The model_patch an Arm produced, read off its inner record: the last `SelectedPatch` event's
    `model_patch`. This is the SWE-bench Arm CONTRACT — a topology is a valid arm iff it emits a
    SelectedPatch carrying the diff. Empty string if the Arm emitted none (no candidate survived) ->
    graded not-resolved, never a crash."""
    patches = [e["payload"]["model_patch"] for e in record if e.get("kind") == "SelectedPatch"]
    return str(patches[-1]) if patches else ""


def suspect_files_from_record(record: Sequence[Mapping[str, Any]]) -> tuple[str, ...]:
    """The LAST SuspectFiles event's file list on the record — the suspect set the localizer
    landed on for this instance. Empty tuple if no SuspectFiles event fired (a coding record,
    a topology that skipped localization, or a run whose localizer died before emitting)."""
    suspects = [e["payload"] for e in record if e.get("kind") == "SuspectFiles"]
    if not suspects:
        return ()
    return tuple(suspects[-1].get("files", ()))


def _recall_metrics(
    suspect_files: Sequence[str], gold_patch: str
) -> tuple[float | None, bool | None]:
    """Compute (recall_at_k, full_recall_at_k) from the suspect set + the gold patch's touched
    files. F2 fix (review 2026-08-08). Returns (None, None) when there's no gold patch on the
    instance (a synthetic case with no ground-truth fix) so a coding assay's oracle doesn't
    fabricate a localization signal from nothing."""
    gold = {
        ln[6:] for ln in gold_patch.splitlines() if ln.startswith("+++ b/") and ln[6:] != "dev/null"
    }
    if not gold:
        return (None, None)
    suspect_set = set(suspect_files)
    hits = len(gold & suspect_set)
    return (hits / len(gold), gold.issubset(suspect_set))


class SwebenchRecordOracle:
    """The SWE-bench Oracle — constructs Result directly rather than
    routing through `ExternalGraderOracle`'s lambda wrapper, so the extra typed fields
    (`grader_error_band`, `recall_at_k`, `full_recall_at_k`) ride on every graded Result. Reads
    `SelectedPatch.model_patch` and `SuspectFiles.files` off the record, and `ground_truth`
    (the instance dict) for the gold patch. Grades via the official Docker harness. `run-and-
    observe` (replayable=False) — the verdict is captured once per run.

    Satisfies the Oracle protocol; `run_arm_on_case` (assay/run.py:77) calls `.grade(record,
    ground_truth) -> Result`."""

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
        # H-3 (ratified 2026-08-10): route the real grade through `run_swebench_one` so the
        # grader owns container lifecycle + wall-clock, and the NO_VERDICT states carry
        # typed reason strings from the closed `_HARNESS_REASONS` set.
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
        # compute recall metrics unconditionally — a graded Result carries them even when
        # the model_patch is empty (localization can be right while repair fails), so the writeup
        # can attribute the ceiling correctly.
        suspects = suspect_files_from_record(events)
        gold_patch = str(ground_truth.get("patch", "")) if isinstance(ground_truth, Mapping) else ""
        recall, full_recall = _recall_metrics(suspects, gold_patch)

        patch = model_patch_from_record(events)
        if not patch.strip():
            # No patch on the record means the topology produced none — a definite FAIL,
            # not a NO_VERDICT. The harness never ran because there was nothing to grade.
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
        # drop edits to the GRADE's test files at the grade boundary (#72 NET 1): the inflation
        # guard, applied HERE so a topology that emits a raw diff (no internal drop, e.g. the
        # repair topology) can't weaken a graded test or collide with the held-out test_patch.
        # Harness-side — the topology never sees test_patch.
        if isinstance(ground_truth, Mapping) and ground_truth.get("test_patch"):
            from research.swebench.workspace import filter_diff, graded_test_files

            patch = filter_diff(
                patch, drop_files=frozenset(graded_test_files(str(ground_truth["test_patch"])))
            )
            if not patch.strip():
                # After the graded-test-file drop the patch is empty — same FAIL semantics
                # as "no model_patch on the record" (nothing to grade).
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
    """Sprint 196 (roadmap v2 S6, part 2 of 2): the projection oracle for the
    `swebench_solve_and_grade_topology`. Reads exactly one `GradeResult` event off the
    cell's record and returns a `Result` — the AUDIT of the grade re-derives from the
    record deterministically (`replayable=True`). The GRADE ITSELF (pytest inside Docker)
    remains non-deterministic; the recorded `GradeResult` event is what re-derives.

    Contrast with `SwebenchRecordOracle` (Sprint 143+): the old oracle called
    `run_swebench_one` at grade time — the harness ran INSIDE the oracle, `replayable=False`.
    The new oracle just reads the event that the grade producer already emitted onto the
    cell's record during the run. The grade producer's Sprint-195 wrapper does the harness
    subprocess call once at run time; the oracle projects the result.

    No `GradeResult` on the record → the topology never selected a patch. Sprint 200a
    distinguishes two sub-cases at the oracle: (a) the essential producers ran cleanly
    but produced no `SelectedPatch` (Exhausted / NO_LOCALIZATION / NO_APPLICABLE_EDIT) —
    returns `Verdict.FAIL, reason=""` because the arm honestly submitted nothing to grade;
    (b) an essential producer (`solve` or `grader`) emitted `substrate.ProducerFailed` on
    the record before quiescence — returns `Verdict.NO_VERDICT` with the reason
    classified via `classify_reason_string`, because the topology's mechanism broke rather
    than the model failing to solve. The distinction lands at the row level so the report
    can count docker-failed cells apart from no-patch cells.
    """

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
        # Localization recall for the writeup (F2 fix) — same as the record-oracle
        # path. The GradeResult is the primary; recall lands on Result too.
        suspects = suspect_files_from_record(events)
        gold_patch = str(ground_truth.get("patch", "")) if isinstance(ground_truth, Mapping) else ""
        recall, full_recall = _recall_metrics(suspects, gold_patch)

        # Find the GradeResult on the record. Sprint 196's `swebench_solve_and_grade_topology`
        # emits exactly one when the trigger fires; if no SelectedPatch was emitted, no
        # GradeResult follows and the oracle takes the no-grade fallback branch below.
        grades = [e["payload"] for e in events if e["kind"] == "GradeResult"]
        if not grades:
            # Sprint 200a: distinguish the two no-grade sub-cases via `substrate.ProducerFailed`
            # on `solve` or `grader`. A docker-rc=125 solve producer that dies without emitting
            # SelectedPatch previously landed as `verdict=fail, reason=""`, indistinguishable
            # from a Draft-Exhausted honest "no patch to grade" state. Row-level distinction
            # lets the report count mechanism failures apart from arm failures.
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
        gr = grades[-1]  # last GradeResult wins; the topology's Once() trigger emits exactly one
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
    """Public constructor for `SwebenchLogProjectionOracle` — Sprint 196's replacement for
    `swebench_record_oracle` when the runner uses `swebench_solve_and_grade_topology`."""
    return SwebenchLogProjectionOracle(grader_error_band=grader_error_band)


def swebench_record_oracle(
    *,
    report_root: Path | str,
    dataset_name: str,
    model_name: str = DEFAULT_MODEL_NAME,
    grade: Callable[[str, str], bool | HarnessOutcome] | None = None,
    grader_error_band: float | None = _LITE_GRADER_ERROR_BAND,
) -> SwebenchRecordOracle:
    """Returns a `SwebenchRecordOracle` configured for `run_swebench_grade` to read and grade a
    run's record directly, threading `recall_at_k`, `full_recall_at_k`, and `grader_error_band`
    through to the batch grader."""
    return SwebenchRecordOracle(
        report_root=report_root,
        dataset_name=dataset_name,
        model_name=model_name,
        grade=grade,
        grader_error_band=grader_error_band,
    )


# 2026-08-09 batch-grade path (review item 1). Pre-fix, every cell called `run_swebench` inline
# → one fresh `run_evaluation` subprocess per cell → 1500 harness starts on pass 1 for zero
# parallelism (`max_workers=1`). The swebench harness natively accepts a batch predictions file
# and parallelises via `max_workers=N`. Deferring the grade to end-of-sweep and firing ONE
# `run_swebench` per arm cuts grade wall from ~37h (1500 × 90s serial) to ~1-2h.
#
# The oracle is split into TWO phases:
#   Phase 1 (during the sweep): `SwebenchExtractOnlyOracle.grade()` extracts the patch off the
#     record and returns a placeholder Result (passed=False, detail="deferred: patch=<len>"). No
#     docker.
#   Phase 2 (after the sweep): `batch_grade_from_records(records_dir, instances, ...)` walks
#     every record, builds a batch predictions file, calls `run_swebench` ONCE with
#     `max_workers=N`, reads the per-instance reports, returns {instance_id -> resolved: bool}.
#     The confirmatory runner then rewrites cells.jsonl replacing every deferred row's
#     `passed` and `detail` fields with the real grade.
class SwebenchExtractOnlyOracle:
    """Deferred-grade sibling of `SwebenchRecordOracle` for the batch path. `.grade()` extracts
    the patch off the record and returns a placeholder with `detail="deferred: patch=<len>"`.
    Docker never fires here. The runner reconstitutes the real grade via
    `batch_grade_from_records` after the sweep."""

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
            # No patch on the record — definite FAIL, not NO_VERDICT (the harness never had
            # anything to grade).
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
        # graded-test-file filter still applies at extract time so the batch grader sees the
        # clean patch (same #72 NET 1 discipline as `SwebenchRecordOracle.grade`).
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
        # Deferred placeholder — the runner batch-grades after the sweep. NO_VERDICT is the
        # honest interim state; the batch grade overwrites it with the real verdict when the
        # harness reports back. Reason `harness_error` names the deferred state honestly at
        # the closed-set boundary (the batch overwrite replaces it with empty on pass/fail).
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
