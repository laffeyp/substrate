---
id: 269
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 269 — the oracles read a cell in one place

## scope

The three oracles of `oracles.py` read a record and its ground truth through one class, `_GradedCell`, which also makes their `Result`. Each oracle then says only how it reaches its verdict. Recall is measured by the functions of `localize.py`.

## prerequisites

- 263 (writes `added_files` and `instance_id_of`)
- 264 (writes `without_graded_tests`)
- 268 (writes `assay_run_id`)

## context_files

- `../standards/python-form.md`, rules 12, 15, 16 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/assay/oracle.py`
- `research/swebench/oracles.py`, with its imports as card 013 leaves them
- `research/swebench/solver/localize.py`, `research/swebench/solver/records.py`
- `research/tests/swebench/test_assay_swebench.py`, `test_log_projection_oracle_producer_failed.py` and `test_solve_and_grade_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The three classes and the five functions keep their names, their parameters and their defaults, and each `Result` keeps its verdict, score, detail, reason, band and recall.
- `PRODUCER_FAILED` is still a name of the module.
- A grade whose verdict is an unknown word gives no verdict.
- Where the gold patch changes no file, recall is `None`, and not the `1.0` that `recall_at_k` gives for an empty set.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/oracles.py`
- `research/tests/swebench/test_assay_swebench.py`, one test

### Edits

1. **`research/swebench/oracles.py`**, the whole file. New:

```python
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
```

2. **`research/tests/swebench/test_assay_swebench.py`**. Old:

```python
def test_recall_metrics_computed():
    from research.swebench.oracles import _recall_metrics

    gold_patch = "+++ b/src/a.py\n+++ b/src/b.py\n+++ b/src/c.py\n"
    r, full = _recall_metrics(["src/a.py", "src/b.py", "src/other.py"], gold_patch)
    assert r == pytest.approx(2 / 3)
    assert full is False
    r, full = _recall_metrics(["src/a.py", "src/b.py", "src/c.py", "extra.py"], gold_patch)
    assert r == pytest.approx(1.0)
    assert full is True
    r, full = _recall_metrics(["nothing.py"], gold_patch)
    assert r == pytest.approx(0.0)
    assert full is False
    r, full = _recall_metrics(["a.py"], "")
    assert r is None and full is None
```

New:

```python
@pytest.mark.parametrize(
    ("suspects", "recall", "is_full"),
    [
        (["src/a.py", "src/b.py", "src/other.py"], 2 / 3, False),
        (["src/a.py", "src/b.py", "src/c.py", "extra.py"], 1.0, True),
        (["nothing.py"], 0.0, False),
    ],
)
def test_the_recall_of_a_cell_is_the_share_of_the_gold_files_suspected(suspects, recall, is_full):
    oracle = swebench_record_oracle(report_root="/unused", dataset_name="d")
    gold_patch = "+++ b/src/a.py\n+++ b/src/b.py\n+++ b/src/c.py\n"

    result = oracle.grade(
        _record(("SuspectFiles", {"files": suspects})),
        {"instance_id": "x", "patch": gold_patch},
    )

    assert result.recall_at_k == pytest.approx(recall)
    assert result.full_recall_at_k is is_full
```

### Content assertions

- `sh -c '! git grep -n "_recall_metrics" -- research'`
- `sh -c 'test "$(grep -c "Result($" research/swebench/oracles.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/oracles.py research/tests/swebench/test_assay_swebench.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/oracles.py research/tests/swebench/test_assay_swebench.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/oracles.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench research/tests/assay/test_assay_oracle.py` returns 0

## observation contract

The tests grade records by each oracle and read every field of the result.

## rules

- 12: nine `Result(…)` with the same five arguments become one. Recall was worked out here and in `localize.py`.
- 13: the harness is the default grader, and a caller may give another: Strategy, held as a function.
- 15: what a cell's record and ground truth say is asked of one object.
- 16: a recorded grade is read as a `GradeResult`.

## done criteria

Each oracle holds only its own way to a verdict.

## notes

The last case of `test_recall_metrics_computed`, an empty gold patch, is `test_swebench_record_oracle_recall_none_on_missing_gold_or_suspects`, which stands in the same file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and one test of it, one concept.
