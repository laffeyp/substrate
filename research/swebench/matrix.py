# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the host, container and repair arms and the suite that compares them on SWE-bench."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Callable, Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any, cast

from research.assay.suite import Arm, Case, Suite
from research.swebench.container_agent import solve_in_container
from research.swebench.grade_producer import grade_piece
from research.swebench.host import solve_on_host
from research.swebench.oracles import swebench_record_oracle
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.firewall import refuse_unscreened
from research.swebench.solver.records import GradeResult, SelectedPatch
from research.swebench.suite import PreparedPayload, safe_case_id
from research.swebench.utils import instance_id_of
from substrate import Initial, Producer, Topology, any_of, quiescence, threshold_count
from substrate_language_models.model_call import Responder
from substrate_language_models.ollama.responder import OllamaResponder
from substrate_language_models.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    RateLimitedResponder,
    SemaphorePool,
)

_QUOTAS: dict[str, Callable[[], ProviderQuota]] = {
    "free": OllamaQuota.free,
    "pro": OllamaQuota.pro,
    "max": OllamaQuota.max_tier,
    "local": OllamaQuota.local,
}


class _BackendKind(StrEnum):
    SOLVE = "solve"


class Backend(Topology):
    def __init__(self, solve: Callable[[], str]) -> None:
        solver = _solve_producer(solve)
        super().__init__(
            producers=(solver,),
            initial=(Initial(solver, None),),
            termination=any_of(threshold_count(SelectedPatch.__name__, 1), quiescence()),
        )


class BackendWithGrade(Topology):
    def __init__(
        self,
        solve: Callable[[], str],
        *,
        instance_id: str,
        dataset_name: str,
        model_name: str,
        run_id: str,
        report_dir: Path | str,
        grade_timeout_seconds: int,
        split: str = "test",
        namespace: str = "swebench",
    ) -> None:
        solver = _solve_producer(solve)
        grader, grade = grade_piece(
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=run_id,
            report_dir=report_dir,
            timeout_seconds=grade_timeout_seconds,
            split=split,
            namespace=namespace,
        )
        super().__init__(
            producers=(solver, grader),
            triggers=(grade,),
            initial=(Initial(solver, None),),
            termination=any_of(threshold_count(GradeResult.__name__, 1), quiescence()),
        )


def _solve_producer(solve: Callable[[], str]) -> Producer[Any, Any]:
    async def solve_body(_given: None) -> AsyncIterator[SelectedPatch]:
        patch = await asyncio.to_thread(solve)
        yield SelectedPatch(slot=0, model_patch=patch, reason="backend")

    return Producer(solve_body, (SelectedPatch,), name=_BackendKind.SOLVE, deterministic=False)


def ollama_quota_from_environment() -> ProviderQuota:
    tier = os.environ.get("SWEBENCH_OLLAMA_TIER", "local").lower()
    if tier not in _QUOTAS:
        raise SystemExit(
            f"SWEBENCH_OLLAMA_TIER={tier!r} unknown — must be one of free | pro | max | local."
        )
    return _QUOTAS[tier]()


def wrap_ollama(
    model: str, quota: ProviderQuota, max_tokens: int, gates: SemaphorePool
) -> Responder:
    inner = OllamaResponder(model, max_tokens=max_tokens, wait_when_busy=False)
    return RateLimitedResponder(inner, key=f"ollama:{model}", quota=quota, gates=gates)


def ollama_responders(
    models: Sequence[str], n: int, *, max_tokens: int, gates: SemaphorePool
) -> list[Responder]:
    quota = ollama_quota_from_environment()
    return [wrap_ollama(models[slot % len(models)], quota, max_tokens, gates) for slot in range(n)]


def host_arm(name: str, role: str, *, model: str, max_tokens: int = 2048) -> Arm:
    def build(case: Case) -> Topology:
        responder = OllamaResponder(model, max_tokens=max_tokens)
        return Backend(lambda: solve_on_host(case.ground_truth, responder))

    return Arm(name=name, role=role, build=build)


def container_arm(
    name: str, role: str, *, model: str, max_steps: int = 8, max_tokens: int = 2048
) -> Arm:
    def build(case: Case) -> Topology:
        responder = OllamaResponder(model, max_tokens=max_tokens)
        return Backend(
            lambda: solve_in_container(case.ground_truth, responder, max_steps=max_steps)
        )

    return Arm(name=name, role=role, build=build)


def container_solve_and_grade_arm(
    name: str,
    role: str,
    *,
    model: str,
    report_root: Path | str,
    dataset_name: str,
    model_name: str = "substrate",
    grade_timeout_seconds: int = 1800,
    max_steps: int = 8,
    max_tokens: int = 2048,
    split: str = "test",
    namespace: str = "swebench",
) -> Arm:
    def build(case: Case) -> Topology:
        responder = OllamaResponder(model, max_tokens=max_tokens)
        instance_id = instance_id_of(case.ground_truth)
        return BackendWithGrade(
            lambda: solve_in_container(case.ground_truth, responder, max_steps=max_steps),
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=f"{name}-{safe_case_id(instance_id)}",
            report_dir=report_root,
            grade_timeout_seconds=grade_timeout_seconds,
            split=split,
            namespace=namespace,
        )

    return Arm(name=name, role=role, build=build)


def swebench_repair_arm(
    name: str,
    *,
    models: Sequence[str],
    n: int,
    max_rounds: int,
    role: str = "full",
    max_tokens: int = 2048,
    repro_k: int = 1,
    gates: SemaphorePool | None = None,
) -> Arm:
    if n < 1:
        raise ValueError(f"n must be >= 1; got {n}")
    pool = SemaphorePool() if gates is None else gates

    def build(case: Case) -> Topology:
        refuse_unscreened(case.ground_truth)
        payload = _prepared_payload(case)
        responders = ollama_responders(models, n, max_tokens=max_tokens, gates=pool)
        return repair_from_payload(payload, responders, n=n, max_rounds=max_rounds)

    return Arm(name=name, role=role, build=build)


def _prepared_payload(case: Case) -> PreparedPayload:
    if "base_checkout" not in case.payload:
        raise ValueError(
            f"matrix arm on case {case.case_id!r}: `case.payload` is empty. Cases fed into a "
            " matrix arm must go through `prepare_swebench_case` upstream so the "
            "PreparedPayload is populated (image, spec, regression_files, passed_at_base, ...)."
        )
    return cast(PreparedPayload, case.payload)


def repair_from_payload(
    payload: PreparedPayload, responders: Sequence[Responder], *, n: int, max_rounds: int
) -> SwebenchRepair:
    return SwebenchRepair(
        responders=responders,
        base_checkout=payload["base_checkout"],
        issue=payload["issue"],
        repo_skeleton=payload["repo_skeleton"],
        known_files=set(payload["known_files"]),
        n=n,
        max_rounds=max_rounds,
    )


def swebench_matrix_suite(
    instances: Sequence[dict[str, Any]],
    arms: Sequence[Arm],
    *,
    report_root: str,
    dataset_name: str,
    control_arm: str,
    name: str = "swebench-matrix",
    version: str = "0.1",
    equivalence_margin: float = 0.2,
    pass_k: int = 1,
) -> Suite:
    cases = tuple(
        Case(case_id=safe_case_id(instance["instance_id"]), payload={}, ground_truth=instance)
        for instance in instances
    )
    return Suite(
        name=name,
        version=version,
        cases=cases,
        arms=tuple(arms),
        oracle=swebench_record_oracle(report_root=report_root, dataset_name=dataset_name),
        control_arm=control_arm,
        primary_metric="resolved",
        null_rule=(
            "primary endpoint = instances resolved (official held-out grade). A non-control Arm is "
            "compared to the control by paired McNemar + a two-level bootstrap on Delta-pass^k; "
            "'equivalent' requires the CI inside +/-margin AND n at the power floor (~90 at margin .20) — "
            "below it the verdict is 'underpowered', never read as equivalence."
        ),
        equivalence_margin=equivalence_margin,
        pass_k=pass_k,
    )


__all__ = [
    "Backend",
    "BackendWithGrade",
    "container_arm",
    "container_solve_and_grade_arm",
    "host_arm",
    "ollama_quota_from_environment",
    "ollama_responders",
    "repair_from_payload",
    "swebench_matrix_suite",
    "swebench_repair_arm",
    "wrap_ollama",
]
