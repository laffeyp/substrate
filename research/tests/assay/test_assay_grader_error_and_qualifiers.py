# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests Result.grader_error_band and the ensemble and split qualifiers on each ArmReport."""

from __future__ import annotations

import pytest

from research.assay import Result, build_report, run_suite
from research.assay.oracle import EXTERNAL_GRADER
from research.tests.assay.demo_suite import demo_suite
from substrate_assays.assay_format import Verdict


def _result(**band) -> Result:
    return Result(
        verdict=Verdict.PASS,
        score=1.0,
        metric="resolved",
        oracle_class=EXTERNAL_GRADER,
        replayable=False,
        **band,
    )


def test_result_grader_error_band_defaults_none() -> None:
    assert _result().grader_error_band is None


def test_result_grader_error_band_round_trips() -> None:
    assert _result(grader_error_band=0.078).grader_error_band == pytest.approx(0.078)


def test_the_band_of_a_result_cannot_be_changed() -> None:
    result = _result(grader_error_band=0.02)

    with pytest.raises(AttributeError, match="immutable"):
        result.grader_error_band = 0.5  # type: ignore[misc]


async def test_arm_report_qualifiers_default_empty(tmp_path) -> None:
    suite = demo_suite()

    report = build_report(suite, await run_suite(suite, tmp_path, trials=1))

    assert {(arm.model_ensemble_id, arm.split_id) for arm in report.arms} == {("", "")}


async def test_arm_report_qualifiers_stamped_when_passed(tmp_path) -> None:
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)

    report = build_report(
        suite,
        results,
        model_ensemble_id="kimi-k2.6+glm-5.1+nemotron-3-super",
        split_id="swebench-lite@2026-08-08",
    )

    assert {(arm.model_ensemble_id, arm.split_id) for arm in report.arms} == {
        ("kimi-k2.6+glm-5.1+nemotron-3-super", "swebench-lite@2026-08-08")
    }
