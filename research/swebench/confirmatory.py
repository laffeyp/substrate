# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers of the confirmatory SWE-bench run: error reasons, cell rows, arm sets, model checks."""

from __future__ import annotations

import json
import os
import subprocess
from collections import defaultdict
from collections.abc import Callable
from itertools import zip_longest
from pathlib import Path
from typing import Any, NamedTuple

from msgspec import Struct
from msgspec.structs import asdict

from research.assay.run import CellOutcome, UsageTotals
from research.assay.suite import Arm, Case
from research.swebench.arms import swebench_solve_and_grade_arm, swebench_solver_arm
from research.swebench.errors import SwebenchRunnerError
from research.swebench.matrix import (
    container_arm,
    container_solve_and_grade_arm,
    swebench_repair_arm,
)
from research.swebench.solver.firewall import FirewallViolationError
from substrate_assays.assay_format import (
    REASON_FIREWALL_VIOLATION,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    CellSource,
    Verdict,
    classify_reason_string,
)
from substrate_language_models.exceptions import ProviderRateLimitedError
from substrate_language_models.rate_limit import SemaphorePool

_ERROR_UNCLASSIFIED = "unclassified_error"
_KNOWN_EDGES = ("docker", "container", "git")
_NO_USAGE = UsageTotals(0, 0, 0, 0, False)
_PREFLIGHT_URL = "http://127.0.0.1:11434/api/chat"
_PREFLIGHT_SECONDS = 30.0

type ArmSet = tuple[list[Arm], dict[str, dict[str, object]], str]


def classify_cell_error(exc: BaseException) -> tuple[str, bool]:
    if isinstance(exc, SwebenchRunnerError):
        return (exc.reason, False)
    if isinstance(exc, ProviderRateLimitedError):
        return (REASON_RATE_LIMITED, False)
    if isinstance(exc, FirewallViolationError):
        return (f"{REASON_FIREWALL_VIOLATION}:{exc.reason}", False)
    if isinstance(exc, TimeoutError):
        return (REASON_TIMED_OUT, False)
    message = repr(exc).lower()
    reason = classify_reason_string(message)
    is_known = (
        isinstance(exc, subprocess.CalledProcessError)
        or reason != REASON_HARNESS_ERROR
        or any(edge in message for edge in _KNOWN_EDGES)
    )
    return (reason, False) if is_known else (_ERROR_UNCLASSIFIED, True)


class _Judged(NamedTuple):
    verdict: Verdict
    reason: str
    detail: str
    reproduction: str = ""
    recall_at_k: float | None = None
    full_recall_at_k: bool | None = None


def shape_row(
    outcome: CellOutcome, config_fingerprint: str, run_identifier: str
) -> dict[str, object]:
    judged = _judged_error(outcome) if outcome.source is CellSource.ERROR else _judged(outcome)
    is_measured = outcome.source is CellSource.RUN
    usage = outcome.usage or _NO_USAGE
    return {
        "arm": outcome.arm.name,
        "role": outcome.arm.role,
        "case_id": outcome.case.case_id,
        "trial": outcome.trial,
        "verdict": judged.verdict.value,
        "reason": judged.reason,
        "passed": judged.verdict is Verdict.PASS,
        "source": outcome.source.value,
        "detail": judged.detail,
        "elapsed_ms": outcome.elapsed_ms if is_measured else None,
        "root": outcome.root,
        "config_fp": config_fingerprint,
        "run_id": run_identifier,
        "prompt_tokens": usage.prompt_tokens if is_measured else None,
        "completion_tokens": usage.completion_tokens if is_measured else None,
        "inference_ms": usage.inference_ms if is_measured else None,
        "model_calls": usage.model_calls if is_measured else None,
        "estimated": usage.estimated,
        "reproduction": judged.reproduction,
        "recall_at_k": judged.recall_at_k,
        "full_recall_at_k": judged.full_recall_at_k,
    }


def _judged_error(outcome: CellOutcome) -> _Judged:
    if outcome.exception is None:
        raise ValueError(f"the cell {outcome.root} ended in an error and carries none")
    reason = outcome.exception_reason
    error = f"{type(outcome.exception).__name__}: {str(outcome.exception)[:280]}"
    is_refused = reason.startswith(REASON_FIREWALL_VIOLATION)
    return _Judged(
        verdict=Verdict.NO_VERDICT,
        reason=REASON_FIREWALL_VIOLATION if is_refused else reason,
        detail=f"{reason}: {error}",
    )


def _judged(outcome: CellOutcome) -> _Judged:
    result = outcome.result
    if result is None:
        raise ValueError(f"the cell {outcome.root} has no result")
    unexplained = result.verdict is Verdict.NO_VERDICT and not result.reason
    return _Judged(
        verdict=result.verdict,
        reason=_reason_from_detail(result.detail) if unexplained else result.reason,
        detail=result.detail,
        reproduction=outcome.reproduction,
        recall_at_k=result.recall_at_k,
        full_recall_at_k=result.full_recall_at_k,
    )


def _reason_from_detail(detail: str) -> str:
    _before, marker, reason = detail.rpartition(" reason=")
    return reason.strip() if marker else REASON_HARNESS_ERROR


def write_cases_sidecar(cases: list[tuple[Case, dict[str, object]]], cells_path: Path) -> None:
    path = cells_path.parent / f"{cells_path.stem}.cases.json"
    entries = [
        {
            "case_id": case.case_id,
            "instance_id": str(instance["instance_id"]),
            "repo": instance.get("repo"),
            "base_commit": instance.get("base_commit"),
            "version": instance.get("version"),
            "image": case.payload["image"],
            "regression_files": case.payload["regression_files"],
            "exclude": case.payload["exclude"],
            "passed_at_base": case.payload["passed_at_base"],
        }
        for case, instance in cases
    ]
    path.write_text(json.dumps(entries, indent=2, sort_keys=True))


class _Asked(Struct, frozen=True):
    models: list[str]
    arms_mode: str
    arm_name: str
    role: str
    draft_count: int
    ensemble: list[str]
    matched_compute_calls: int
    reproduction_count: int
    scratch: Path
    dataset: str
    control_arm: str


class _Drafts(Struct, frozen=True):
    models: list[str]
    n: int
    max_rounds: int


def build_arms_for_mode(
    *,
    models: list[str],
    arms_mode: str,
    arm_name: str,
    role: str,
    draft_count: int,
    ensemble: list[str],
    matched_compute_calls: int,
    reproduction_count: int,
    scratch: Path,
    dataset: str,
    control_arm: str,
) -> ArmSet:
    if arms_mode not in _BUILDERS:
        raise SystemExit(
            f"SWEBENCH_ARMS={arms_mode!r} unknown — one of solver | pass1 | matrix | solve_and_grade"
        )
    asked = _Asked(
        models=models,
        arms_mode=arms_mode,
        arm_name=arm_name,
        role=role,
        draft_count=draft_count,
        ensemble=ensemble,
        matched_compute_calls=matched_compute_calls,
        reproduction_count=reproduction_count,
        scratch=scratch,
        dataset=dataset,
        control_arm=control_arm,
    )
    return _BUILDERS[arms_mode](asked)


def _solver_arms(asked: _Asked) -> ArmSet:
    drafts = _Drafts(models=asked.models, n=asked.draft_count, max_rounds=2)
    arm = swebench_solver_arm(
        name=asked.arm_name, role=asked.role, models=drafts.models, n=drafts.n
    )
    return [arm], {arm.name: asdict(drafts)}, asked.control_arm


def _pass1_arms(asked: _Asked) -> ArmSet:
    if not asked.ensemble:
        raise SystemExit("SWEBENCH_ARMS=pass1 requires SWEBENCH_ENSEMBLE=<comma-sep models>.")
    drafts = _Drafts(models=asked.ensemble, n=len(asked.ensemble), max_rounds=2)
    arm = swebench_repair_arm(
        "n_drafts_repair_ensemble",
        models=drafts.models,
        n=drafts.n,
        max_rounds=drafts.max_rounds,
        role="full",
    )
    return [arm], {arm.name: asdict(drafts)}, arm.name


def _matrix_arms(asked: _Asked) -> ArmSet:
    _refuse_incomplete_matrix(asked)
    strong = asked.models[0]
    one = [strong]
    drafted = asked.draft_count
    gates = SemaphorePool()
    repairs = [
        ("single_draft_baseline", "baseline", _Drafts(one, 1, 1)),
        ("n_drafts_no_correction", "ablation", _Drafts(one, drafted, 1)),
        ("n_drafts_repair", "full", _Drafts(one, drafted, 2)),
        ("n_drafts_repair_ensemble", "full", _Drafts(asked.ensemble, len(asked.ensemble), 2)),
        ("baseline_matched_compute", "baseline", _Drafts(one, asked.matched_compute_calls, 1)),
    ]
    max_steps = int(os.environ.get("SWEBENCH_TOOL_STEPS", "8"))
    arms = [_drafting_arm(asked, name, role, drafts, gates) for name, role, drafts in repairs]
    arms.append(_tool_loop_arm(asked, strong, max_steps))
    parameters = {name: asdict(drafts) for name, _role, drafts in repairs}
    parameters["tool_loop_container"] = {"models": one, "max_steps": max_steps}
    is_named = asked.control_arm != asked.arm_name
    return arms, parameters, asked.control_arm if is_named else "single_draft_baseline"


def _refuse_incomplete_matrix(asked: _Asked) -> None:
    if not asked.ensemble:
        raise SystemExit(f"SWEBENCH_ARMS={asked.arms_mode} requires SWEBENCH_ENSEMBLE=...")
    if asked.matched_compute_calls <= 0:
        raise SystemExit(f"SWEBENCH_ARMS={asked.arms_mode} requires SWEBENCH_K=<int>.")


def _drafting_arm(
    asked: _Asked, name: str, role: str, drafts: _Drafts, gates: SemaphorePool
) -> Arm:
    if asked.arms_mode == "solve_and_grade":
        return swebench_solve_and_grade_arm(
            name,
            role=role,
            models=drafts.models,
            report_root=asked.scratch / "grade",
            dataset_name=asked.dataset,
            n=drafts.n,
            max_rounds=drafts.max_rounds,
            gates=gates,
        )
    return swebench_repair_arm(
        name,
        models=drafts.models,
        n=drafts.n,
        max_rounds=drafts.max_rounds,
        role=role,
        repro_k=asked.reproduction_count,
        gates=gates,
    )


def _tool_loop_arm(asked: _Asked, model: str, max_steps: int) -> Arm:
    if asked.arms_mode == "solve_and_grade":
        return container_solve_and_grade_arm(
            "tool_loop_container",
            role="ablation",
            model=model,
            report_root=asked.scratch / "grade",
            dataset_name=asked.dataset,
            max_steps=max_steps,
        )
    return container_arm("tool_loop_container", role="ablation", model=model, max_steps=max_steps)


_BUILDERS: dict[str, Callable[[_Asked], ArmSet]] = {
    "solver": _solver_arms,
    "pass1": _pass1_arms,
    "matrix": _matrix_arms,
    "solve_and_grade": _matrix_arms,
}


def preflight_models(models: list[str]) -> None:
    if not models or os.environ.get("SWEBENCH_SKIP_MODEL_PREFLIGHT", "0") == "1":
        return
    print(f"model pre-flight: pinging {len(models)} declared model(s)...", flush=True)
    dead: list[tuple[str, int | str]] = []
    for model in models:
        fault = _fault_of(model)
        if fault is None:
            print(f"  {model}: ok", flush=True)
            continue
        dead.append((model, fault))
        told = f"HTTP {fault}" if isinstance(fault, int) else fault
        print(f"  {model}: {told} — DEAD", flush=True)
    if dead:
        raise SystemExit(
            f"model pre-flight FAILED: {len(dead)} dead model(s): {dead}. "
            "Set SWEBENCH_SKIP_MODEL_PREFLIGHT=1 to override."
        )


def _fault_of(model: str) -> int | str | None:
    import httpx

    question = {"model": model, "messages": [{"role": "user", "content": "ok"}], "stream": False}
    try:
        answer = httpx.post(_PREFLIGHT_URL, json=question, timeout=_PREFLIGHT_SECONDS)
    except httpx.HTTPError as error:
        return repr(error)
    return None if answer.status_code == 200 else answer.status_code


def interleave_by_repo(ds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_repo: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    for instance in ds:
        by_repo[str(instance["repo"])].append(instance)
    rounds = zip_longest(*(by_repo[repo] for repo in sorted(by_repo)))
    return [instance for of_each in rounds for instance in of_each if instance is not None]
