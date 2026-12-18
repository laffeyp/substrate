# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the container solve-and-grade topology end to end against Docker and the harness."""

from __future__ import annotations

import subprocess

import pytest

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from research.swebench.matrix import _backend_topology_with_grade


def _docker_up() -> bool:
    try:
        p = subprocess.run(
            ["docker", "version", "--format", "{{.Client.Version}}"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return p.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def _flask_image_cached() -> bool:
    try:
        p = subprocess.run(
            ["docker", "images", "-q", "swebench/sweb.eval.x86_64.pallets_1776_flask-4045:latest"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return bool(p.stdout.strip())
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


@pytest.mark.swebench_harness
@pytest.mark.timeout(300)
async def test_backend_topology_with_grade_fires_end_to_end(tmp_path):
    if not _docker_up():
        pytest.skip("Docker daemon did not answer `docker version` within 15 s")
    if not _flask_image_cached():
        pytest.skip("swebench flask-4045 eval image not cached, or `docker images` timed out")
    stub_patch = "diff --git a/x b/x\n"

    topo = _backend_topology_with_grade(
        lambda: stub_patch,
        instance_id="pallets__flask-4045",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="substrate-test",
        run_id="s199d-e2e",
        report_dir=tmp_path / "reports",
        grade_timeout_seconds=180,
    )
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised", f"run must finalise; got {result.status}"

    events = list(read_record(tmp_path / "run"))
    selected = [e for e in events if e["kind"] == "SelectedPatch"]
    grades = [e for e in events if e["kind"] == "GradeResult"]

    assert len(selected) == 1, f"expected one SelectedPatch; got {len(selected)}"
    assert selected[0]["payload"]["model_patch"] == stub_patch
    assert len(grades) == 1, (
        f"expected one GradeResult on the record; got {len(grades)}. "
        "If zero: the grader trigger did not fire on SelectedPatch, or the grader "
        "raised before emitting."
    )
    grade_payload = grades[0]["payload"]
    assert grade_payload["instance_id"] == "pallets__flask-4045"
    assert grade_payload["verdict"] in ("fail", "no_verdict"), (
        f"unexpected verdict {grade_payload['verdict']!r}; expected fail or no_verdict"
    )
