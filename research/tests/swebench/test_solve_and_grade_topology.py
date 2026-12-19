# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the solve-and-grade topology and the log-projection oracle that reads its GradeResult."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


def _fixture_repo() -> str:
    d = tempfile.mkdtemp()
    (Path(d) / "m.py").write_text("def f(x):\n    return x\n")
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    subprocess.run(["git", "add", "."], cwd=d, check=True)
    subprocess.run(
        ["git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "-m", "init"],
        cwd=d,
        check=True,
    )
    return d


def test_solve_and_grade_topology_builds(tmp_path):
    from research.swebench.solve_and_grade import swebench_solve_and_grade_topology

    topo = swebench_solve_and_grade_topology(
        base_checkout=_fixture_repo(),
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

    emitted = {producer.kind: producer.emits for producer in topo.producers}
    assert "grader" in emitted, f"expected 'grader' producer kind; got {sorted(emitted)}"
    assert "GradeResult" in {event_type.__name__ for event_type in emitted["grader"]}


def test_log_projection_oracle_reads_grade_result_pass(tmp_path):
    from research.assay.oracle import LOG_PROJECTION
    from substrate.evaluation.assay_format import Verdict
    from research.swebench.oracles import swebench_log_projection_oracle

    oracle = swebench_log_projection_oracle()
    record = [
        {"kind": "substrate.RunStarted", "payload": {}},
        {
            "kind": "GradeResult",
            "payload": {"instance_id": "test__instance", "verdict": "pass", "reason": ""},
        },
        {"kind": "substrate.RunFinalised", "payload": {}},
    ]
    result = oracle.grade(record, {"instance_id": "test__instance", "patch": "diff --git"})
    assert result.verdict is Verdict.PASS
    assert result.score == 1.0
    assert result.oracle_class == LOG_PROJECTION
    assert result.replayable is True
    assert result.reason == ""


def test_log_projection_oracle_reads_grade_result_fail_with_reason(tmp_path):
    from substrate.evaluation.assay_format import Verdict
    from research.swebench.oracles import swebench_log_projection_oracle

    oracle = swebench_log_projection_oracle()
    record = [
        {
            "kind": "GradeResult",
            "payload": {
                "instance_id": "test__instance",
                "verdict": "no_verdict",
                "reason": "timed_out",
            },
        },
    ]
    result = oracle.grade(record, {"instance_id": "test__instance", "patch": ""})
    assert result.verdict is Verdict.NO_VERDICT
    assert result.score == 0.0
    assert result.reason == "timed_out"
    assert "reason=timed_out" in result.detail


def test_log_projection_oracle_no_grade_result_returns_fail():
    from substrate.evaluation.assay_format import Verdict
    from research.swebench.oracles import swebench_log_projection_oracle

    oracle = swebench_log_projection_oracle()
    record = [
        {"kind": "substrate.RunStarted", "payload": {}},
        {"kind": "RepairSummary", "payload": {"outcome": "no_localization"}},
        {"kind": "substrate.RunFinalised", "payload": {}},
    ]
    result = oracle.grade(record, {"instance_id": "test__instance", "patch": ""})
    assert result.verdict is Verdict.FAIL
    assert result.score == 0.0
    assert "no GradeResult on record" in result.detail
    assert result.replayable is True
