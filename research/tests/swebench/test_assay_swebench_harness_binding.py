# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the SWE-bench harness binding against the installed package and live Docker runs."""

from __future__ import annotations

import shutil

import pytest

_ANCHOR_INSTANCE = "pallets__flask-4045"
_DATASET = "princeton-nlp/SWE-bench_Lite"


def _skip_if_not_enabled() -> None:
    if shutil.which("docker") is None:
        pytest.skip("docker not on PATH — the harness runs each instance in Docker")
    try:
        import swebench  # noqa: F401  # imported for its side effect (availability check)
    except ImportError:
        pytest.skip("swebench not importable — install the official harness to run this test")
    try:
        from datasets import load_dataset  # noqa: F401
    except ImportError:
        pytest.skip("datasets not importable — needed to load the SWE-bench Lite instance dict")


def _instance() -> dict:
    from datasets import load_dataset

    ds = load_dataset(_DATASET, split="test")
    return next(row for row in ds if row["instance_id"] == _ANCHOR_INSTANCE)


def test_constants_verify_against_installed_swebench() -> None:
    try:
        import swebench  # noqa: F401
    except ImportError:
        pytest.skip("swebench not importable — the constants check needs the package installed")
    from research.swebench.predictions import verify_constants

    verify_constants()


pytestmark_docker = pytest.mark.swebench_harness


@pytest.mark.swebench_harness
def test_gold_patch_grades_resolved(tmp_path) -> None:
    _skip_if_not_enabled()
    from research.swebench.harness import run_swebench
    from research.swebench.predictions import DEFAULT_MODEL_NAME, make_prediction, read_resolved

    inst = _instance()
    run_id = "harness-binding-gold"
    predictions = [make_prediction(_ANCHOR_INSTANCE, inst["patch"])]

    run_swebench(
        predictions,
        dataset_name=_DATASET,
        run_id=run_id,
        instance_ids=[_ANCHOR_INSTANCE],
        report_dir=tmp_path,
        max_workers=1,
    )
    resolved = read_resolved(tmp_path, run_id, DEFAULT_MODEL_NAME, _ANCHOR_INSTANCE)
    assert resolved is True, (
        f"gold patch on {_ANCHOR_INSTANCE} did NOT resolve — the binding drifted "
        f"(check docs/swebench/swebench-bridge-mapping.md against the installed swebench version)"
    )


@pytest.mark.swebench_harness
def test_empty_patch_does_not_grade_resolved(tmp_path) -> None:
    _skip_if_not_enabled()
    from research.swebench.harness import grade_patch

    resolved = grade_patch(_ANCHOR_INSTANCE, "", report_root=tmp_path, dataset_name=_DATASET)
    assert resolved is False, "empty patch grading True is a binding failure"
