# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the container solve-and-grade topology end to end against Docker and the harness."""

from __future__ import annotations

import subprocess

import pytest

from example_topologies.recorded_events import recorded
from research.swebench.matrix import BackendWithGrade
from research.swebench.solver.records import GradeResult, SelectedPatch

_IMAGE = "swebench/sweb.eval.x86_64.pallets_1776_flask-4045:latest"
_PATCH = "diff --git a/x b/x\n"


def _docker_answer(*arguments: str) -> str:
    try:
        answer = subprocess.run(
            ["docker", *arguments], capture_output=True, text=True, timeout=15, check=True
        )
    except (subprocess.SubprocessError, FileNotFoundError):
        return ""
    return answer.stdout.strip()


@pytest.mark.swebench_harness
@pytest.mark.timeout(300)
async def test_a_backend_with_a_grade_fires_end_to_end(tmp_path):
    if not _docker_answer("version", "--format", "{{.Client.Version}}"):
        pytest.skip("Docker daemon did not answer `docker version` within 15 s")
    if not _docker_answer("images", "-q", _IMAGE):
        pytest.skip("swebench flask-4045 eval image not cached, or `docker images` timed out")
    backend = BackendWithGrade(
        lambda: _PATCH,
        instance_id="pallets__flask-4045",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="substrate-test",
        run_id="s199d-e2e",
        report_dir=tmp_path / "reports",
        grade_timeout_seconds=180,
    )

    result = await backend.run(tmp_path / "run")

    assert result.status == "finalised"
    (selected,) = recorded(tmp_path / "run", SelectedPatch)
    assert selected.model_patch == _PATCH
    (grade,) = recorded(tmp_path / "run", GradeResult)
    assert grade.instance_id == "pallets__flask-4045"
    assert grade.verdict in ("fail", "no_verdict")
