# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the SWE-bench harness binding against the installed package and live Docker runs."""

from __future__ import annotations

import shutil
from types import ModuleType

import pytest

from research.swebench.harness import grade_patch, run_swebench
from research.swebench.predictions import (
    DEFAULT_MODEL_NAME,
    make_prediction,
    read_resolved,
    verify_constants,
)

_ANCHOR_INSTANCE = "pallets__flask-4045"
_DATASET = "princeton-nlp/SWE-bench_Lite"


@pytest.fixture
def datasets() -> ModuleType:
    if shutil.which("docker") is None:
        pytest.skip("docker not on PATH — the harness runs each instance in Docker")
    pytest.importorskip("swebench", reason="the official harness is not installed")
    return pytest.importorskip("datasets", reason="needed to load the instance")


@pytest.fixture
def anchor(datasets: ModuleType) -> dict:
    rows = datasets.load_dataset(_DATASET, split="test")
    return next(row for row in rows if row["instance_id"] == _ANCHOR_INSTANCE)


def test_constants_verify_against_installed_swebench() -> None:
    pytest.importorskip("swebench", reason="the constants check needs the package installed")

    verify_constants()


@pytest.mark.swebench_harness
def test_gold_patch_grades_resolved(tmp_path, anchor) -> None:
    run_id = "harness-binding-gold"

    run_swebench(
        [make_prediction(_ANCHOR_INSTANCE, anchor["patch"])],
        dataset_name=_DATASET,
        run_id=run_id,
        instance_ids=[_ANCHOR_INSTANCE],
        report_dir=tmp_path,
        max_workers=1,
    )

    assert read_resolved(tmp_path, run_id, DEFAULT_MODEL_NAME, _ANCHOR_INSTANCE) is True, (
        f"gold patch on {_ANCHOR_INSTANCE} did NOT resolve — the binding drifted "
        f"(check docs/swebench/swebench-bridge-mapping.md against the installed swebench version)"
    )


@pytest.mark.swebench_harness
@pytest.mark.usefixtures("datasets")
def test_empty_patch_does_not_grade_resolved(tmp_path) -> None:
    resolved = grade_patch(_ANCHOR_INSTANCE, "", report_root=tmp_path, dataset_name=_DATASET)

    assert resolved is False, "empty patch grading True is a binding failure"
