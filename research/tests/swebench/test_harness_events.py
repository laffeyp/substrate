# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what one call of the SWE-bench harness gives, and the events it writes to stderr."""

from __future__ import annotations

import json
import subprocess

import pytest

from research.swebench.harness import HarnessOutcome, run_swebench_one
from substrate_assays.assay_format import Verdict

_INSTANCE = "test__instance"
_PATCH = "diff --git a/x b/x\n"


@pytest.fixture
def graded(tmp_path):
    def grade(model_patch: str) -> HarnessOutcome:
        return run_swebench_one(
            _INSTANCE,
            model_patch,
            dataset_name="princeton-nlp/SWE-bench_Lite",
            model_name="test-model",
            run_id="test-run",
            report_dir=tmp_path,
            timeout_seconds=60,
        )

    return grade


def _harness_answers(monkeypatch, answer):
    commands = []

    def harness(command, **_options):
        commands.append(command)
        if command[0] == "docker":
            return subprocess.CompletedProcess(command, 0)
        return answer(command)

    monkeypatch.setattr(subprocess, "run", harness)
    return commands


def _exits(returncode, stderr=""):
    return lambda command: subprocess.CompletedProcess(command, returncode, "", stderr)


def _raises(error):
    def answer(_command):
        raise error

    return answer


def _writes_a_report(folder, *, resolved):
    def answer(command):
        report = folder / "test-run" / "test-model" / _INSTANCE / "report.json"
        report.parent.mkdir(parents=True)
        report.write_text(json.dumps({_INSTANCE: {"resolved": resolved}}))
        return subprocess.CompletedProcess(command, 0, "", "")

    return answer


def test_an_empty_patch_fails_without_the_harness(graded, boundary_events):
    assert graded("") == HarnessOutcome(verdict=Verdict.FAIL, detail="empty patch")

    fired, completed = boundary_events("harness")
    assert [fired["kind"], completed["kind"]] == ["HarnessCallFired", "HarnessCompleted"]
    assert fired["payload"] == {
        "instance_id": _INSTANCE,
        "patch_bytes": 0,
        "run_id": "test-run",
        "timeout_seconds": 60,
    }
    assert completed["payload"].pop("wall_ms") >= 0
    assert completed["payload"] == {
        "detail": "empty patch",
        "instance_id": _INSTANCE,
        "reason": "",
        "verdict": "fail",
    }


@pytest.mark.parametrize(("resolved", "verdict"), [(True, Verdict.PASS), (False, Verdict.FAIL)])
def test_a_report_gives_the_verdict(
    monkeypatch, tmp_path, graded, boundary_events, resolved, verdict
):
    _harness_answers(monkeypatch, _writes_a_report(tmp_path, resolved=resolved))

    assert graded(_PATCH) == HarnessOutcome(
        verdict=verdict, detail=f"resolved={resolved} for {_INSTANCE}"
    )

    _fired, read, completed = boundary_events("harness")
    assert read["kind"] == "HarnessReportRead"
    assert read["payload"] == {"instance_id": _INSTANCE, "resolved": resolved}
    assert completed["kind"] == "HarnessCompleted"
    assert completed["payload"]["verdict"] == verdict.value


def test_the_harness_is_asked_for_one_instance(monkeypatch, tmp_path, graded):
    commands = _harness_answers(monkeypatch, _writes_a_report(tmp_path, resolved=True))

    graded(_PATCH)

    ((_python, *asked),) = commands
    assert asked == [
        *("-m", "swebench.harness.run_evaluation"),
        *("--dataset_name", "princeton-nlp/SWE-bench_Lite"),
        *("--split", "test"),
        *("--instance_ids", _INSTANCE),
        *("--predictions_path", str(tmp_path / "preds_test-run.jsonl")),
        *("--max_workers", "1"),
        *("--run_id", "test-run"),
        *("--timeout", "60"),
        *("--namespace", "swebench"),
        *("--report_dir", str(tmp_path)),
        *("--cache_level", "env"),
    ]


def test_a_harness_past_its_limit_is_killed_and_gives_no_verdict(
    monkeypatch, graded, boundary_events
):
    commands = _harness_answers(
        monkeypatch, _raises(subprocess.TimeoutExpired(cmd="harness", timeout=120))
    )

    outcome = graded(_PATCH)

    assert (outcome.verdict, outcome.reason) == (Verdict.NO_VERDICT, "timed_out")
    assert commands[-1] == ["docker", "kill", "sweb.eval.test__instance.test-run"]
    _fired, ended = boundary_events("harness")
    assert ended["kind"] == "HarnessTimeout"
    assert ended["payload"]["deadline_s"] == 60


@pytest.mark.parametrize(
    ("answer", "reason", "error_class"),
    [
        (_raises(FileNotFoundError("python")), "harness_error", "FileNotFoundError"),
        (_exits(1, "boom"), "container_crashed", "ContainerCrashed"),
        (_exits(0), "harness_error", "MissingReport"),
    ],
)
def test_a_harness_that_leaves_no_report_gives_no_verdict(
    monkeypatch, graded, boundary_events, answer, reason, error_class
):
    _harness_answers(monkeypatch, answer)

    outcome = graded(_PATCH)

    assert (outcome.verdict, outcome.reason) == (Verdict.NO_VERDICT, reason)
    _fired, ended = boundary_events("harness")
    assert ended["kind"] == "HarnessError"
    assert ended["payload"]["error_class"] == error_class


def test_a_crash_tells_the_end_of_its_stderr(monkeypatch, graded, boundary_events):
    _harness_answers(monkeypatch, _exits(1, "boom"))

    assert graded(_PATCH).detail == "exit=1 stderr_tail='boom'"

    _fired, ended = boundary_events("harness")
    assert (ended["payload"]["returncode"], ended["payload"]["stderr_tail"]) == (1, "boom")
