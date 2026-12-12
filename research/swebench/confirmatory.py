# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import asyncio
import json
import os
import subprocess
from pathlib import Path
from typing import Any, cast

from research.assay.run import CellOutcome, UsageTotals
from research.assay.suite import Arm, Case
from substrate.assay_format import (
    REASON_FIREWALL_VIOLATION,
    REASON_HARNESS_ERROR,
    REASON_RATE_LIMITED,
    REASON_TIMED_OUT,
    CellSource,
    Verdict,
    classify_reason_string,
)
from research.swebench.errors import SwebenchRunnerError
from research.swebench.matrix import (
    container_arm,
    container_solve_and_grade_arm,
    swebench_repair_arm,
)
from research.swebench.arms import swebench_solve_and_grade_arm, swebench_solver_arm
from substrate.agents.rate_limit import ProviderRateLimited, SemaphorePool
from research.swebench.solver.firewall import FirewallViolation

# ── SWE-bench cell-error taxonomy ─────────────────────────────────────────────
# H-3 (ratified 2026-08-10): runner-side error reasons flow from the shared
# _HARNESS_REASONS closed set at assay/swebench.py. Typed exceptions carry .reason
# directly; the string-repr fallback covers untyped library exceptions.
_ERROR_UNCLASSIFIED = "unclassified_error"


def _reason_from_detail(detail: str) -> str:
    """Pull `reason=<name>` out of a Result.detail line (legacy oracle path)."""
    marker = " reason="
    if marker in detail:
        return detail.rsplit(marker, 1)[1].strip()
    return REASON_HARNESS_ERROR


def classify_cell_error(exc: BaseException) -> tuple[str, bool]:
    """Classify one cell's exception into (typed_reason, halt_bool). Halt=True halts the
    sweep with the traceback; Halt=False writes an ERROR outcome and continues.

    Design v3 (ratified 2026-08-10) + F4: typed exceptions FIRST — `SwebenchRunnerError`
    subclasses carry `.reason` from the shared `_HARNESS_REASONS` closed set. String-repr
    fallback catches the untyped-exception legacy path (subprocess.CalledProcessError,
    generic OSError, third-party libraries raising RuntimeError)."""
    if isinstance(exc, SwebenchRunnerError):
        return (exc.reason, False)
    if isinstance(exc, ProviderRateLimited):
        return (REASON_RATE_LIMITED, False)
    if isinstance(exc, FirewallViolation):
        return (f"{REASON_FIREWALL_VIOLATION}:{exc.reason}", False)
    if isinstance(exc, TimeoutError | asyncio.TimeoutError):
        return (REASON_TIMED_OUT, False)
    # Sprint 200a: route the string-repr fallback through `classify_reason_string` at
    # `assay/swebench.py` — one source of truth shared with `SwebenchLogProjectionOracle`.
    # `classify_reason_string` returns a `_HARNESS_REASONS` value for docker/git/rate-limit
    # substrings; anything else falls through to REASON_HARNESS_ERROR at the string level.
    # Runner-side we UPGRADE the harness_error fallback to unclassified_error (halt) so an
    # unexpected exception class doesn't get silently absorbed as a flake.
    # subprocess.CalledProcessError (git subprocess errors) always routes as git_error even if its
    # repr doesn't say "git".
    message = repr(exc).lower()
    if isinstance(exc, subprocess.CalledProcessError):
        # subprocess errors always classify (docker/git present in argv), don't halt.
        return (classify_reason_string(message), False)
    reason = classify_reason_string(message)
    if (
        reason == REASON_HARNESS_ERROR
        and "docker" not in message
        and "container" not in message
        and "git" not in message
    ):
        # Genuine unknown — halt so an unfamiliar exception class doesn't get papered over.
        return (_ERROR_UNCLASSIFIED, True)
    return (reason, False)


_ZERO = UsageTotals(0, 0, 0, 0, False)


def _row(
    arm_name: str,
    role: str,
    case_id: str,
    trial: int,
    verdict: Verdict,
    source: CellSource,
    u: UsageTotals,
    elapsed: int,
    root: str,
    config_fingerprint: str,
    run_identifier: str,
    detail: str = "",
    reason: str = "",
    reproduction: str = "",
    recall_at_k: float | None = None,
    full_recall_at_k: bool | None = None,
) -> dict[str, object]:
    measured = source is CellSource.RUN
    return {
        "arm": arm_name,
        "role": role,
        "case_id": case_id,
        "trial": trial,
        "verdict": verdict.value,
        "reason": reason,
        "passed": verdict is Verdict.PASS,
        "source": source.value,
        "detail": detail,
        "elapsed_ms": elapsed if measured else None,
        "root": root,
        "config_fp": config_fingerprint,
        "run_id": run_identifier,
        "prompt_tokens": u.prompt_tokens if measured else None,
        "completion_tokens": u.completion_tokens if measured else None,
        "inference_ms": u.inference_ms if measured else None,
        "model_calls": u.model_calls if measured else None,
        "estimated": u.estimated,
        "reproduction": reproduction,
        "recall_at_k": recall_at_k,
        "full_recall_at_k": full_recall_at_k,
    }


def shape_row(
    outcome: CellOutcome, config_fingerprint: str, run_identifier: str
) -> dict[str, object]:
    """Translate a CellOutcome into the SWE-bench cells-JSONL row shape. Sprint 199b
    replaces the pre-fold inline row-write inside `cell()`."""
    arm_name = outcome.arm.name
    role = outcome.arm.role
    case_id = outcome.case.case_id
    trial = outcome.trial
    if outcome.source is CellSource.ERROR:
        # `firewall_violation:<detail>` collapses to REASON_FIREWALL_VIOLATION on the wire;
        # detail carries the specifics.
        exc = outcome.exception
        assert exc is not None
        raw_reason = outcome.exception_reason
        wire_reason = (
            REASON_FIREWALL_VIOLATION
            if raw_reason.startswith(REASON_FIREWALL_VIOLATION)
            else raw_reason
        )
        return _row(
            arm_name,
            role,
            case_id,
            trial,
            Verdict.NO_VERDICT,
            CellSource.ERROR,
            _ZERO,
            0,
            outcome.root,
            config_fingerprint,
            run_identifier,
            detail=f"{raw_reason}: {type(exc).__name__}: {str(exc)[:280]}",
            reason=wire_reason,
            reproduction="",
        )
    assert outcome.result is not None
    reason = outcome.result.reason or (
        ""
        if outcome.result.verdict is not Verdict.NO_VERDICT
        else _reason_from_detail(outcome.result.detail)
    )
    usage = outcome.usage or _ZERO
    return _row(
        arm_name,
        role,
        case_id,
        trial,
        outcome.result.verdict,
        outcome.source,
        usage,
        outcome.elapsed_ms,
        outcome.root,
        config_fingerprint,
        run_identifier,
        detail=outcome.result.detail,
        reason=reason,
        reproduction=outcome.reproduction,
        recall_at_k=outcome.result.recall_at_k,
        full_recall_at_k=outcome.result.full_recall_at_k,
    )


def write_cases_sidecar(cases: list[tuple[Case, dict[str, object]]], cells_path: Path) -> None:
    path = cells_path.parent / f"{cells_path.stem}.cases.json"
    payload = [
        {
            "case_id": case.case_id,
            "instance_id": str(inst["instance_id"]),
            "repo": inst.get("repo"),
            "base_commit": inst.get("base_commit"),
            "version": inst.get("version"),
            "image": case.payload["image"],
            "regression_files": case.payload["regression_files"],
            "exclude": case.payload["exclude"],
            "passed_at_base": case.payload["passed_at_base"],
        }
        for case, inst in cases
    ]
    path.write_text(json.dumps(payload, indent=2, sort_keys=True))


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
) -> tuple[list[Arm], dict[str, dict[str, object]], str]:
    """Build the arm set + per-arm parameters (fed into pre-reg gate) + control arm name.

    Modes: `solver` (single arm), `pass1` (ensemble only), `matrix` (5 arms via
    swebench_repair_arm + container_arm), `solve_and_grade` (Sprint 197's log-projection
    path — the 4 repair arms only; container_arm excluded because it needs a grade-producer
    fold that hasn't landed).
    """
    strong = models[0]
    # ONE pool for every arm in the run: wrappers for one model share one gate across arms.
    gates = SemaphorePool()

    if arms_mode == "solver":
        arm = swebench_solver_arm(
            name=arm_name, role=role, models=models, n=draft_count, gates=gates
        )
        return [arm], {arm_name: {"models": models, "n": draft_count, "max_rounds": 2}}, control_arm

    if arms_mode == "pass1":
        if not ensemble:
            raise SystemExit("SWEBENCH_ARMS=pass1 requires SWEBENCH_ENSEMBLE=<comma-sep models>.")
        ens = swebench_repair_arm(
            "n_drafts_repair_ensemble",
            models=ensemble,
            n=len(ensemble),
            max_rounds=2,
            role="full",
            gates=gates,
        )
        return (
            [ens],
            {"n_drafts_repair_ensemble": {"models": ensemble, "n": len(ensemble), "max_rounds": 2}},
            "n_drafts_repair_ensemble",
        )

    if arms_mode in ("matrix", "solve_and_grade"):
        if not ensemble:
            raise SystemExit(f"SWEBENCH_ARMS={arms_mode} requires SWEBENCH_ENSEMBLE=...")
        if matched_compute_calls <= 0:
            raise SystemExit(f"SWEBENCH_ARMS={arms_mode} requires SWEBENCH_K=<int>.")
        tool_steps = int(os.environ.get("SWEBENCH_TOOL_STEPS", "8"))

        matrix_spec: list[dict[str, object]] = [
            {
                "name": "single_draft_baseline",
                "role": "baseline",
                "kind": "repair",
                "models": [strong],
                "n": 1,
                "max_rounds": 1,
            },
            {
                "name": "n_drafts_no_correction",
                "role": "ablation",
                "kind": "repair",
                "models": [strong],
                "n": draft_count,
                "max_rounds": 1,
            },
            {
                "name": "n_drafts_repair",
                "role": "full",
                "kind": "repair",
                "models": [strong],
                "n": draft_count,
                "max_rounds": 2,
            },
            {
                "name": "n_drafts_repair_ensemble",
                "role": "full",
                "kind": "repair",
                "models": list(ensemble),
                "n": len(ensemble),
                "max_rounds": 2,
            },
            {
                "name": "baseline_matched_compute",
                "role": "baseline",
                "kind": "repair",
                "models": [strong],
                "n": matched_compute_calls,
                "max_rounds": 1,
            },
        ]
        # Sprint 199d: `container_solve_and_grade_arm` lets the container arm join
        # `solve_and_grade` mode under the log-projection oracle. Pre-Sprint-199d only the
        # record-oracle `matrix` mode carried it.
        matrix_spec.append(
            {
                "name": "tool_loop_container",
                "role": "ablation",
                "kind": "container",
                "models": [strong],
                "max_steps": tool_steps,
            }
        )

        arms: list[Arm] = []
        parameters: dict[str, dict[str, object]] = {}
        for spec in matrix_spec:
            if spec["kind"] == "repair":
                if arms_mode == "solve_and_grade":
                    arm = swebench_solve_and_grade_arm(
                        str(spec["name"]),
                        role=str(spec["role"]),
                        models=cast("list[str]", spec["models"]),
                        report_root=scratch / "grade",
                        dataset_name=dataset,
                        n=int(cast(int, spec["n"])),
                        max_rounds=int(cast(int, spec["max_rounds"])),
                        gates=gates,
                    )
                else:
                    arm = swebench_repair_arm(
                        str(spec["name"]),
                        models=cast("list[str]", spec["models"]),
                        n=int(cast(int, spec["n"])),
                        max_rounds=int(cast(int, spec["max_rounds"])),
                        role=str(spec["role"]),
                        repro_k=reproduction_count,
                        gates=gates,
                    )
                parameters[str(spec["name"])] = {
                    "models": spec["models"],
                    "n": spec["n"],
                    "max_rounds": spec["max_rounds"],
                }
            elif spec["kind"] == "container":
                if arms_mode == "solve_and_grade":
                    arm = container_solve_and_grade_arm(
                        str(spec["name"]),
                        role=str(spec["role"]),
                        model=cast("list[str]", spec["models"])[0],
                        report_root=scratch / "grade",
                        dataset_name=dataset,
                        max_steps=int(cast(int, spec["max_steps"])),
                    )
                else:
                    arm = container_arm(
                        str(spec["name"]),
                        role=str(spec["role"]),
                        model=cast("list[str]", spec["models"])[0],
                        max_steps=int(cast(int, spec["max_steps"])),
                    )
                parameters[str(spec["name"])] = {
                    "models": spec["models"],
                    "max_steps": spec["max_steps"],
                }
            else:
                raise SystemExit(f"unknown arm kind {spec['kind']!r}")
            arms.append(arm)

        control = control_arm if control_arm != arm_name else "single_draft_baseline"
        return arms, parameters, control

    raise SystemExit(
        f"SWEBENCH_ARMS={arms_mode!r} unknown — one of solver | pass1 | matrix | solve_and_grade"
    )


def preflight_models(models: list[str]) -> None:
    """Ping every declared model; halt at startup if any doesn't respond. A dead model
    produces silent zero-patch rows across every arm — fail loud, not with 1800 fake fails."""
    if not models or os.environ.get("SWEBENCH_SKIP_MODEL_PREFLIGHT", "0") == "1":
        return
    import httpx

    print(f"model pre-flight: pinging {len(models)} declared model(s)...", flush=True)
    dead: list[tuple[str, int | str]] = []
    for m in models:
        try:
            r = httpx.post(
                "http://127.0.0.1:11434/api/chat",
                json={"model": m, "messages": [{"role": "user", "content": "ok"}], "stream": False},
                timeout=30.0,
            )
            if r.status_code != 200:
                dead.append((m, r.status_code))
                print(f"  {m}: HTTP {r.status_code} — DEAD", flush=True)
            else:
                print(f"  {m}: ok", flush=True)
        except httpx.HTTPError as exc:
            dead.append((m, repr(exc)))
            print(f"  {m}: {exc!r} — DEAD", flush=True)
    if dead:
        raise SystemExit(
            f"model pre-flight FAILED: {len(dead)} dead model(s): {dead}. "
            "Set SWEBENCH_SKIP_MODEL_PREFLIGHT=1 to override."
        )


def interleave_by_repo(ds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deterministic round-robin across repos so 8 concurrent workers pick 8 different
    repos rather than 8 astropy instances back-to-back."""
    from collections import defaultdict

    by_repo: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for inst in ds:
        by_repo[str(inst["repo"])].append(inst)
    interleaved: list[dict[str, Any]] = []
    position = {r: 0 for r in by_repo}
    while any(position[r] < len(v) for r, v in by_repo.items()):
        for repo in sorted(by_repo):
            i = position[repo]
            if i < len(by_repo[repo]):
                interleaved.append(by_repo[repo][i])
                position[repo] = i + 1
    return interleaved
