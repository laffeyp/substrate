# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the solve-and-grade topology and the log-projection oracle that reads its GradeResult."""

from __future__ import annotations

import pytest

from research.assay.oracle import LOG_PROJECTION
from research.swebench.oracles import swebench_log_projection_oracle
from research.swebench.solve_and_grade import SwebenchSolveAndGrade
from research.swebench.solver.records import GradeResult, RepairSummary, SelectedPatch
from substrate import read_record
from substrate_assays.assay_format import Verdict


@pytest.fixture
def solve_and_grade(git_repository, tmp_path) -> SwebenchSolveAndGrade:
    return SwebenchSolveAndGrade(
        base_checkout=str(git_repository({"m.py": b"def f(x):\n    return x\n"})),
        issue="off by one",
        repo_skeleton="m.py\n",
        known_files={"m.py"},
        instance_id="test__instance",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="test-model",
        run_id="test-run",
        report_dir=tmp_path / "reports",
        grade_timeout_seconds=60,
        n=1,
        max_rounds=1,
    )


def _graded(payload):
    record = [
        {"kind": "substrate.RunStarted", "payload": {}},
        {"kind": "GradeResult", "payload": payload},
        {"kind": "substrate.RunFinalised", "payload": {}},
    ]
    truth = {"instance_id": "test__instance", "patch": "diff --git"}
    return swebench_log_projection_oracle().grade(record, truth)


def test_the_topology_grades_what_the_repair_selects(solve_and_grade):
    (grade,) = [trigger for trigger in solve_and_grade.triggers if trigger.id == "grade"]

    assert grade.on is SelectedPatch
    assert grade.start.kind == "grader"
    assert grade.start.emits == (GradeResult,)
    assert "GradeResult" in solve_and_grade.termination_policy.name


async def test_a_repair_that_selects_nothing_ends_without_a_grade(solve_and_grade, tmp_path):
    await solve_and_grade.run(tmp_path / "run")

    kinds = {frame["kind"] for frame in read_record(tmp_path / "run")}
    assert RepairSummary.__name__ in kinds
    assert GradeResult.__name__ not in kinds


def test_log_projection_oracle_reads_grade_result_pass():
    result = _graded({"instance_id": "test__instance", "verdict": "pass", "reason": ""})

    assert result.verdict is Verdict.PASS
    assert result.score == 1.0
    assert result.oracle_class == LOG_PROJECTION
    assert result.replayable is True
    assert result.reason == ""


def test_log_projection_oracle_reads_grade_result_fail_with_reason():
    result = _graded(
        {"instance_id": "test__instance", "verdict": "no_verdict", "reason": "timed_out"}
    )

    assert result.verdict is Verdict.NO_VERDICT
    assert result.score == 0.0
    assert result.reason == "timed_out"
    assert "reason=timed_out" in result.detail


def test_log_projection_oracle_gives_no_verdict_for_a_word_it_does_not_know():
    result = _graded({"instance_id": "test__instance", "verdict": "maybe", "reason": ""})

    assert result.verdict is Verdict.NO_VERDICT
    assert "grade verdict=maybe" in result.detail


def test_log_projection_oracle_no_grade_result_returns_fail():
    record = [
        {"kind": "substrate.RunStarted", "payload": {}},
        {"kind": "RepairSummary", "payload": {"outcome": "no_localization"}},
        {"kind": "substrate.RunFinalised", "payload": {}},
    ]
    truth = {"instance_id": "test__instance", "patch": ""}

    result = swebench_log_projection_oracle().grade(record, truth)

    assert result.verdict is Verdict.FAIL
    assert result.score == 0.0
    assert "no GradeResult on record" in result.detail
    assert result.replayable is True
