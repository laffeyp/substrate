# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the grade producer that turns a harness outcome into one GradeResult."""

from __future__ import annotations

import pytest

from example_topologies.recorded_events import recorded
from research.swebench.grade_producer import grade_piece, grade_producer_factory
from research.swebench.harness import HarnessOutcome
from research.swebench.solver import records
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Initial, Producer, Topology
from substrate_assays.assay_format import Verdict


@pytest.mark.parametrize(
    ("outcome", "verdict", "reason"),
    [
        (HarnessOutcome(verdict=Verdict.PASS, detail="ok"), "pass", ""),
        (HarnessOutcome(verdict=Verdict.FAIL, detail="ok"), "fail", ""),
        (HarnessOutcome(verdict=Verdict.NO_VERDICT, reason="timed_out"), "no_verdict", "timed_out"),
    ],
)
async def test_an_outcome_is_recorded_with_its_word_and_its_reason(outcome, verdict, reason):
    graded = []

    def run_harness(model_patch):
        graded.append(model_patch)
        return outcome

    grade = grade_producer_factory("test__instance", run_harness)

    results = [result async for result in grade({"model_patch": "any"})]

    assert results == [GradeResult(instance_id="test__instance", verdict=verdict, reason=reason)]
    assert graded == ["any"]


async def test_a_selected_patch_is_graded_once(tmp_path):
    async def select(_given):
        yield SelectedPatch(slot=0, model_patch="", reason="test")
        yield SelectedPatch(slot=1, model_patch="", reason="test")

    selector = Producer(select, (SelectedPatch,), deterministic=True)
    grader, grade = grade_piece(
        instance_id="test__instance",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="test-model",
        run_id="test-run",
        report_dir=tmp_path / "reports",
        timeout_seconds=60,
    )

    await Topology(
        producers=(selector, grader), triggers=(grade,), initial=(Initial(selector, None),)
    ).run(tmp_path / "run")

    assert recorded(tmp_path / "run", GradeResult) == [
        GradeResult(instance_id="test__instance", verdict="fail", reason="")
    ]


def test_grade_result_exported_from_records():
    assert "GradeResult" in records.__all__
