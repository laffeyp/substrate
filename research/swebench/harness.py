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
