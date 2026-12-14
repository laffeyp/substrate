# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench external-grader Adapter — Sprint 5.

Binds the assay layer's external-grader Oracle to the OFFICIAL swebench evaluation harness, per
docs/swebench/swebench-bridge-mapping.md (reverse-engineered from the real princeton-nlp/SWE-bench
source, pin 4.1.0). The harness grades by running each instance in Docker and writing a per-instance
report.json with a `resolved` bool — an EXTERNAL, non-deterministic system, so this is an
external-grader Oracle (run-and-observe, NOT replayable), exactly the class the design reserves for
it (design §3).

ENV-GATED (Docker + swebench + image pulls, on the Architect's box, never in this session / CI):
actually invoking the harness — `run_swebench` lazy-imports swebench and is the run-and-observe
truth source whose verdict is captured once. The Adapter never constructs Docker image names by hand
(the `__`->`_1776_` / arch / namespace rules live in swebench's TestSpec); it drives the harness and
reads its reports.

VALIDATION PATH (Architect's box): the harness accepts the literal predictions_path `"gold"` to run
the reference patches — so the binding can be differential-tested (gold must resolve; an empty patch
must not) WITHOUT any topology, isolating Adapter correctness from topology quality. Do that first.

Note: SWE-bench-Live (the contamination-dated split the design wants as PRIMARY) ships its OWN
harness and image set keyed by an `image_key` column — a DISTINCT backend, not wired here; this
module targets the stock swebench harness. SWE-bench-Live is a follow-up backend (bridge mapping
§5.2 / §6).
"""

from __future__ import annotations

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
from substrate.evaluation.assay_format import (
    REASON_CONTAINER_CRASHED,
    REASON_DOCKER_ERROR,
    REASON_FIREWALL_VIOLATION,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    Verdict,
)

_HARNESS_REASONS: frozenset[str] = frozenset(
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


def read_swebench_timeouts(path: Path | None = None) -> dict[str, int]:
    p = path or _SWEBENCH_TIMEOUTS_PATH
    if not p.exists():
        return {}
    return {str(k): int(v) for k, v in json.loads(p.read_text()).items()}


def timeout_for_instance(instance_id: str, table: Mapping[str, int] | None = None) -> int:
    if table is None:
        table = read_swebench_timeouts()
    if "__" in instance_id:
        owner, _, rest = instance_id.partition("__")
        repo = rest.split("-")[0] if "-" in rest else rest
        key = f"{owner}/{repo}"
        if key in table:
            return table[key]
    return _DEFAULT_TIMEOUT_SECONDS


class HarnessOutcome(Struct, frozen=True):
    verdict: Verdict
    reason: str = ""
    detail: str = ""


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
    import contextlib

    from swebench.harness import run_evaluation

    verify_constants()
    rdir = Path(report_dir)
    rdir.mkdir(parents=True, exist_ok=True)
    preds_path = write_predictions(predictions, rdir / f"preds_{run_id}.jsonl")
    with contextlib.chdir(rdir):
        run_evaluation.main(
            dataset_name=dataset_name,
            split=split,
            instance_ids=list(instance_ids),
            predictions_path=str(preds_path),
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
            report_dir=str(rdir),
        )
    model_name = predictions[0][KEY_MODEL] if predictions else DEFAULT_MODEL_NAME
    report_name = f"{model_name.replace('/', '__')}.{run_id}.json"
    for cand in (rdir / report_name, Path.cwd() / report_name):
        if cand.exists():
            return read_run_report(cand)
    raise FileNotFoundError(f"no swebench run report {report_name} in {rdir} or {Path.cwd()}")


def _container_name(instance_id: str, run_id: str) -> str:
    return f"sweb.eval.{instance_id.lower()}.{run_id}"


def _docker_kill(container_name: str) -> None:
    try:
        subprocess.run(
            ["docker", "kill", container_name],
            timeout=30,
            capture_output=True,
            check=False,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        pass


def _emit_harness_event(kind: str, payload: dict[str, Any]) -> None:
    import json as _json
    import sys as _sys
    import time as _time

    line = _json.dumps(
        {"t": _time.time(), "kind": kind, "boundary": "harness", "payload": payload},
        sort_keys=True,
        separators=(",", ":"),
    )
    print(line, file=_sys.stderr, flush=True)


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
    import time as _time

    _started_at = _time.monotonic()
    _emit_harness_event(
        "HarnessCallFired",
        {
            "instance_id": instance_id,
            "run_id": run_id,
            "timeout_seconds": timeout_seconds,
            "patch_bytes": len(model_patch),
        },
    )
    verify_constants()
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)

    if not model_patch.strip():
        _emit_harness_event(
            "HarnessCompleted",
            {
                "instance_id": instance_id,
                "verdict": "fail",
                "reason": "",
                "wall_ms": int((_time.monotonic() - _started_at) * 1000),
                "detail": "empty patch",
            },
        )
        return HarnessOutcome(verdict=Verdict.FAIL, reason="", detail="empty patch")

    pred = make_prediction(instance_id, model_patch, model_name=model_name)
    preds_path = write_predictions([pred], report_dir / f"preds_{run_id}.jsonl")
    container = _container_name(instance_id, run_id)

    cmd = [
        sys.executable,
        "-m",
        "swebench.harness.run_evaluation",
        "--dataset_name",
        dataset_name,
        "--split",
        split,
        "--instance_ids",
        instance_id,
        "--predictions_path",
        str(preds_path),
        "--max_workers",
        "1",
        "--run_id",
        run_id,
        "--timeout",
        str(timeout_seconds),
        "--namespace",
        namespace,
        "--report_dir",
        str(report_dir),
        "--cache_level",
        "env",
    ]
    try:
        proc = subprocess.run(
            cmd,
            timeout=timeout_seconds + 60,
            capture_output=True,
            text=True,
            check=False,
            env=dict(environment),
        )
    except subprocess.TimeoutExpired:
        _docker_kill(container)
        _emit_harness_event(
            "HarnessTimeout",
            {
                "instance_id": instance_id,
                "wall_ms": int((_time.monotonic() - _started_at) * 1000),
                "deadline_s": timeout_seconds,
            },
        )
        return HarnessOutcome(
            verdict=Verdict.NO_VERDICT,
            reason=REASON_TIMED_OUT,
            detail=f"wall-clock exceeded {timeout_seconds}s for {instance_id}",
        )
    except FileNotFoundError as e:
        _emit_harness_event(
            "HarnessError",
            {
                "instance_id": instance_id,
                "wall_ms": int((_time.monotonic() - _started_at) * 1000),
                "error_class": type(e).__name__,
            },
        )
        return HarnessOutcome(
            verdict=Verdict.NO_VERDICT,
            reason=REASON_HARNESS_ERROR,
            detail=f"{type(e).__name__}: {e}",
        )

    try:
        resolved = read_resolved(report_dir, run_id, model_name, instance_id)
    except FileNotFoundError:
        if proc.returncode != 0:
            tail = (proc.stderr or "")[-400:]
            _emit_harness_event(
                "HarnessError",
                {
                    "instance_id": instance_id,
                    "wall_ms": int((_time.monotonic() - _started_at) * 1000),
                    "error_class": "ContainerCrashed",
                    "returncode": proc.returncode,
                    "stderr_tail": tail,
                },
            )
            return HarnessOutcome(
                verdict=Verdict.NO_VERDICT,
                reason=REASON_CONTAINER_CRASHED,
                detail=f"exit={proc.returncode} stderr_tail={tail!r}",
            )
        _emit_harness_event(
            "HarnessError",
            {
                "instance_id": instance_id,
                "wall_ms": int((_time.monotonic() - _started_at) * 1000),
                "error_class": "MissingReport",
            },
        )
        return HarnessOutcome(
            verdict=Verdict.NO_VERDICT,
            reason=REASON_HARNESS_ERROR,
            detail=f"exit=0 but no report.json for {instance_id}",
        )
    _emit_harness_event(
        "HarnessReportRead",
        {"instance_id": instance_id, "resolved": resolved},
    )
    _emit_harness_event(
        "HarnessCompleted",
        {
            "instance_id": instance_id,
            "verdict": "pass" if resolved else "fail",
            "reason": "",
            "wall_ms": int((_time.monotonic() - _started_at) * 1000),
        },
    )
    return HarnessOutcome(
        verdict=Verdict.PASS if resolved else Verdict.FAIL,
        reason="",
        detail=f"resolved={resolved} for {instance_id}",
    )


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
    h = hashlib.sha1(f"{model_name}:{model_patch}".encode(), usedforsecurity=False).hexdigest()[:10]
    run_id = f"assay-{instance_id}-{h}"
    rdir = Path(report_root) / instance_id
    pred = make_prediction(instance_id, model_patch, model_name=model_name)
    run_swebench(
        [pred],
        dataset_name=dataset_name,
        run_id=run_id,
        instance_ids=[instance_id],
        report_dir=rdir,
        max_workers=1,
        namespace=namespace,
    )
    return read_resolved(rdir, run_id, model_name, instance_id)


__all__ = [
    "HarnessOutcome",
    "read_swebench_timeouts",
    "timeout_for_instance",
    "run_swebench",
    "run_swebench_one",
    "grade_patch",
]
