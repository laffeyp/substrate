---
id: 268
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 268 — a harness call names its steps

## scope

`harness.py` starts the harness, reads its verdict and tells its events in separate functions. `evaluate_predictions`, the one call of the harness inside this process, and `assay_run_id`, the name of a graded patch's run, become functions that cards 269 and 270 use too. The tests read the events from stderr, not the kinds from the source.

## prerequisites

- 262 (writes the fixture `boundary_events`)
- 263 (writes `BoundaryEvents`)

## context_files

- `../standards/python-form.md`, rules 9, 12, 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/harness.py`, with its imports as card 013 leaves them
- `research/swebench/predictions.py`, `research/swebench/utils.py`
- `research/tests/swebench/test_harness_events.py`
- `research/tests/swebench/test_assay_swebench.py`, its tests of `run_swebench_one`

## signal contract

### Emits

- none — behavior-preserving. The five events of the stderr log, `HarnessCallFired`, `HarnessReportRead`, `HarnessCompleted`, `HarnessTimeout` and `HarnessError`, keep their fields.

### Consumes

- the files under `context_files`

### Invariants

- `run_swebench`, `run_swebench_one`, `grade_patch`, `timeout_for_instance`, `read_swebench_timeouts` and `HarnessOutcome` keep their parameters, defaults and results. The scripts call them.
- The command, the environment and the limits given to the harness are the same, and so is every `detail`.
- The set of reasons keeps its seven members. It is public now, as `HARNESS_REASONS`, because only a test reads it.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/harness.py`
- `research/tests/swebench/test_harness_events.py`
- `research/tests/swebench/test_assay_swebench.py`, one name, by the command of step 3

### Edits

1. **`research/swebench/harness.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the official SWE-bench evaluation harness and reads back each instance's verdict."""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from msgspec import Struct

from research.swebench.predictions import (
    DEFAULT_MODEL_NAME,
    KEY_MODEL,
    make_prediction,
    read_resolved,
    read_run_report,
    verify_constants,
    write_predictions,
)
from research.swebench.utils import BoundaryEvents
from substrate_assays.assay_format import (
    REASON_CONTAINER_CRASHED,
    REASON_DOCKER_ERROR,
    REASON_FIREWALL_VIOLATION,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    Verdict,
)

HARNESS_REASONS: frozenset[str] = frozenset(
    {
        REASON_TIMED_OUT,
        REASON_CONTAINER_CRASHED,
        REASON_DOCKER_ERROR,
        REASON_HARNESS_ERROR,
        REASON_GIT_ERROR,
        REASON_FIREWALL_VIOLATION,
        REASON_RATE_LIMITED,
    }
)

_DEFAULT_TIMEOUT_SECONDS = 60 * 60
_SWEBENCH_TIMEOUTS_PATH = Path(__file__).parent / "swebench_timeouts.json"
_SECONDS_TO_REPORT = 60
_STDERR_TAIL = 400


class HarnessOutcome(Struct, frozen=True):
    verdict: Verdict
    reason: str = ""
    detail: str = ""


def read_swebench_timeouts(path: Path | None = None) -> dict[str, int]:
    table = path or _SWEBENCH_TIMEOUTS_PATH
    if not table.exists():
        return {}
    return {str(repo): int(seconds) for repo, seconds in json.loads(table.read_text()).items()}


def timeout_for_instance(instance_id: str, table: Mapping[str, int] | None = None) -> int:
    timeouts = read_swebench_timeouts() if table is None else table
    owner, _, numbered_name = instance_id.partition("__")
    return timeouts.get(f"{owner}/{numbered_name.split('-')[0]}", _DEFAULT_TIMEOUT_SECONDS)


def evaluate_predictions(
    predictions: Sequence[Mapping[str, str]],
    *,
    dataset_name: str,
    run_id: str,
    instance_ids: Sequence[str],
    report_dir: Path,
    split: str = "test",
    max_workers: int = 4,
    timeout: int = 1800,
    namespace: str = "swebench",
) -> None:
    from swebench.harness import run_evaluation

    verify_constants()
    report_dir.mkdir(parents=True, exist_ok=True)
    predictions_path = write_predictions(predictions, report_dir / f"preds_{run_id}.jsonl")
    with contextlib.chdir(report_dir):
        run_evaluation.main(
            dataset_name=dataset_name,
            split=split,
            instance_ids=list(instance_ids),
            predictions_path=str(predictions_path),
            max_workers=max_workers,
            force_rebuild=False,
            cache_level="env",
            clean=False,
            open_file_limit=4096,
            run_id=run_id,
            timeout=timeout,
            namespace=namespace,
            rewrite_reports=False,
            modal=False,
            report_dir=str(report_dir),
        )


def run_swebench(
    predictions: Sequence[Mapping[str, str]],
    *,
    dataset_name: str,
    run_id: str,
    instance_ids: Sequence[str],
    report_dir: Path | str,
    split: str = "test",
    max_workers: int = 4,
    timeout: int = 1800,
    namespace: str = "swebench",
) -> dict[str, Any]:
    folder = Path(report_dir)
    evaluate_predictions(
        predictions,
        dataset_name=dataset_name,
        run_id=run_id,
        instance_ids=instance_ids,
        report_dir=folder,
        split=split,
        max_workers=max_workers,
        timeout=timeout,
        namespace=namespace,
    )
    model_name = predictions[0][KEY_MODEL] if predictions else DEFAULT_MODEL_NAME
    report_name = f"{model_name.replace('/', '__')}.{run_id}.json"
    for report in (folder / report_name, Path.cwd() / report_name):
        if report.exists():
            return read_run_report(report)
    raise FileNotFoundError(f"no swebench run report {report_name} in {folder} or {Path.cwd()}")


def run_swebench_one(
    instance_id: str,
    model_patch: str,
    *,
    dataset_name: str,
    model_name: str,
    run_id: str,
    report_dir: Path | str,
    timeout_seconds: int,
    split: str = "test",
    namespace: str = "swebench",
    environment: Mapping[str, str] = os.environ,
) -> HarnessOutcome:
    events = BoundaryEvents("harness", instance_id=instance_id)
    events.write(
        "HarnessCallFired",
        run_id=run_id,
        timeout_seconds=timeout_seconds,
        patch_bytes=len(model_patch),
    )
    verify_constants()
    folder = Path(report_dir)
    folder.mkdir(parents=True, exist_ok=True)
    if not model_patch.strip():
        events.write_timed("HarnessCompleted", verdict="fail", reason="", detail="empty patch")
        return HarnessOutcome(verdict=Verdict.FAIL, detail="empty patch")

    prediction = make_prediction(instance_id, model_patch, model_name=model_name)
    command = _harness_command(
        dataset_name=dataset_name,
        split=split,
        instance_ids=instance_id,
        predictions_path=write_predictions([prediction], folder / f"preds_{run_id}.jsonl"),
        max_workers=1,
        run_id=run_id,
        timeout=timeout_seconds,
        namespace=namespace,
        report_dir=folder,
        cache_level="env",
    )
    try:
        finished = subprocess.run(
            command,
            timeout=timeout_seconds + _SECONDS_TO_REPORT,
            capture_output=True,
            text=True,
            check=False,
            env=dict(environment),
        )
    except subprocess.TimeoutExpired:
        _kill_container(f"sweb.eval.{instance_id.lower()}.{run_id}")
        events.write_timed("HarnessTimeout", deadline_s=timeout_seconds)
        return HarnessOutcome(
            verdict=Verdict.NO_VERDICT,
            reason=REASON_TIMED_OUT,
            detail=f"wall-clock exceeded {timeout_seconds}s for {instance_id}",
        )
    except FileNotFoundError as error:
        events.write_timed("HarnessError", error_class=type(error).__name__)
        return HarnessOutcome(
            verdict=Verdict.NO_VERDICT,
            reason=REASON_HARNESS_ERROR,
            detail=f"{type(error).__name__}: {error}",
        )
    try:
        resolved = read_resolved(folder, run_id, model_name, instance_id)
    except FileNotFoundError:
        return _outcome_without_report(finished, instance_id, events)
    verdict = Verdict.PASS if resolved else Verdict.FAIL
    events.write("HarnessReportRead", resolved=resolved)
    events.write_timed("HarnessCompleted", verdict=verdict.value, reason="")
    return HarnessOutcome(verdict=verdict, detail=f"resolved={resolved} for {instance_id}")


def _harness_command(**options: object) -> list[str]:
    command = [sys.executable, "-m", "swebench.harness.run_evaluation"]
    for name, value in options.items():
        command += [f"--{name}", str(value)]
    return command


def _kill_container(name: str) -> None:
    with contextlib.suppress(subprocess.TimeoutExpired, OSError):
        subprocess.run(["docker", "kill", name], timeout=30, capture_output=True, check=False)


def _outcome_without_report(
    finished: subprocess.CompletedProcess[str], instance_id: str, events: BoundaryEvents
) -> HarnessOutcome:
    if finished.returncode == 0:
        events.write_timed("HarnessError", error_class="MissingReport")
        return HarnessOutcome(
            verdict=Verdict.NO_VERDICT,
            reason=REASON_HARNESS_ERROR,
            detail=f"exit=0 but no report.json for {instance_id}",
        )
    tail = (finished.stderr or "")[-_STDERR_TAIL:]
    events.write_timed(
        "HarnessError",
        error_class="ContainerCrashed",
        returncode=finished.returncode,
        stderr_tail=tail,
    )
    return HarnessOutcome(
        verdict=Verdict.NO_VERDICT,
        reason=REASON_CONTAINER_CRASHED,
        detail=f"exit={finished.returncode} stderr_tail={tail!r}",
    )


def assay_run_id(instance_id: str, model_patch: str, *, model_name: str) -> str:
    digest = hashlib.sha1(f"{model_name}:{model_patch}".encode(), usedforsecurity=False)
    return f"assay-{instance_id}-{digest.hexdigest()[:10]}"


def grade_patch(
    instance_id: str,
    model_patch: str,
    *,
    report_root: Path | str,
    dataset_name: str,
    model_name: str = DEFAULT_MODEL_NAME,
    namespace: str = "swebench",
) -> bool:
    if not model_patch.strip():
        return False
    run_id = assay_run_id(instance_id, model_patch, model_name=model_name)
    report_dir = Path(report_root) / instance_id
    run_swebench(
        [make_prediction(instance_id, model_patch, model_name=model_name)],
        dataset_name=dataset_name,
        run_id=run_id,
        instance_ids=[instance_id],
        report_dir=report_dir,
        max_workers=1,
        namespace=namespace,
    )
    return read_resolved(report_dir, run_id, model_name, instance_id)


__all__ = [
    "HARNESS_REASONS",
    "HarnessOutcome",
    "assay_run_id",
    "evaluate_predictions",
    "read_swebench_timeouts",
    "timeout_for_instance",
    "run_swebench",
    "run_swebench_one",
    "grade_patch",
]
```

2. **`research/tests/swebench/test_harness_events.py`**, the whole file. New:

```python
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
```

3. The name of the reasons in the other test:

```
perl -pi -e 's/\b_HARNESS_REASONS\b/HARNESS_REASONS/g' research/tests/swebench/test_assay_swebench.py
```

### Content assertions

- `sh -c '! git grep -nE "_emit_harness_event|_HARNESS_REASONS" -- research'`
- The one import inside a function is that of the optional extra: `sh -c 'test "$(grep -cE "^ +(from|import) " research/swebench/harness.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/harness.py research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/harness.py research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/harness.py research/tests/swebench/test_harness_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

Named for the close, because they need Docker, the network and the extra `swebench`: `SWEBENCH_HARNESS_ENABLE=1 uv run --locked --extra dev --extra swebench --python 3.12 pytest research/tests/swebench/test_assay_swebench_harness_binding.py`.

## observation contract

The tests run one call with a stand-in for the harness's process, once for each way it can end, and read the events from stderr.

## rules

- 9: `swebench` is imported inside `evaluate_predictions`, and nothing else is imported inside a function.
- 12: the harness is called inside this process in one place, where `batch_grade.py` repeated the call.
- 14: the command, the missing report and the kill each have their function.
- 21: `test_harness_source_contains_five_event_kinds` looked for the kinds in the source. Each of the five is read from stderr by a test now, with the boundary.

## done criteria

Every way a call can end is tested from outside.

## notes

`timeout_for_instance` looked for `__` and `-` before it cut the id. An id without them gives a name no table holds, so the default answers as before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, and one name in another test.
