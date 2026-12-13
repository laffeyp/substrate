# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench matrix — run the backends as Arms over a frozen set and compare them with the real
stats.

Each backend (host / container) becomes a one-producer substrate topology: a producer runs the
backend's solve and emits its patch as a `SelectedPatch`. That makes them genuine Arms, so the
existing assay control plane drives everything unchanged — `run_suite` runs each (Arm × Case ×
Trial), `swebench_record_oracle` grades the SelectedPatch via the official harness, and
`build_report` gives the paired McNemar / two-level bootstrap + the equivalence power floor (n<~90
can't claim equivalence). The first DEFENSIBLE comparison, not n=5 anecdotes.

Token/time note: these arms call the model directly (not the metered Responder path), so no
`ModelUsage` lands on the record yet — the report's token totals are 0 for them; the real wall-clock
(`elapsed_ms`) IS measured (it times the whole solve). Wiring metered calls is a later refinement.
"""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Callable, Sequence
from enum import StrEnum
from typing import Any, cast

from research.assay.suite import Arm, Case, Suite
from research.swebench.container_agent import solve_in_container
from research.swebench.oracles import swebench_record_oracle
from research.swebench.host import solve_on_host
from research.swebench.solver.assemble import swebench_repair_topology
from research.swebench.solver.firewall import FirewallViolation, firewall_check
from research.swebench.solver.records import SelectedPatch
from research.swebench.suite import PreparedPayload, safe_case_id
from substrate import Initial, Producer, Topology, any_of, quiescence, threshold_count
from substrate.agents.model_call import Responder
from substrate.agents.ollama.responder import OllamaResponder
from substrate.agents.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    RateLimitedResponder,
    SemaphorePool,
)


class _BackendKind(StrEnum):
    SOLVE = "solve"


def ollama_quota_from_environment() -> ProviderQuota:
    tier = os.environ.get("SWEBENCH_OLLAMA_TIER", "local").lower()
    if tier == "free":
        return OllamaQuota.free()
    if tier == "pro":
        return OllamaQuota.pro()
    if tier == "max":
        return OllamaQuota.max_tier()
    if tier == "local":
        return OllamaQuota.local()
    raise SystemExit(
        f"SWEBENCH_OLLAMA_TIER={tier!r} unknown — must be one of free | pro | max | local."
    )


def wrap_ollama(
    model: str, quota: ProviderQuota, max_tokens: int, gates: SemaphorePool
) -> Responder:
    inner = OllamaResponder(model, max_tokens=max_tokens, wait_when_busy=False)
    return RateLimitedResponder(inner, key=f"ollama:{model}", quota=quota, gates=gates)


def _solve_producer(solve: Callable[[], str]) -> Producer[Any, Any]:

    async def solve_body(_inp: Any) -> AsyncIterator[SelectedPatch]:
        patch = await asyncio.to_thread(solve)
        yield SelectedPatch(slot=0, model_patch=patch, reason="backend")

    return Producer(solve_body, (SelectedPatch,), name=_BackendKind.SOLVE, deterministic=False)


def _backend_topology(solve: Callable[[], str]) -> Topology:
    solver = _solve_producer(solve)
    return Topology(
        producers=(solver,),
        initial=(Initial(solver, None),),
        termination=any_of(
            threshold_count("SelectedPatch", 1),
            quiescence(),
        ),
    )


def _backend_topology_with_grade(
    solve: Callable[[], str],
    *,
    instance_id: str,
    dataset_name: str,
    model_name: str,
    run_id: str,
    report_dir: Any,
    grade_timeout_seconds: int,
    split: str = "test",
    namespace: str = "swebench",
) -> Topology:
    from research.swebench.grade_producer import grade_piece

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
    return Topology(
        producers=(solver, grader),
        triggers=(grade,),
        initial=(Initial(solver, None),),
        termination=any_of(
            threshold_count("GradeResult", 1),
            quiescence(),
        ),
    )


def host_arm(name: str, role: str, *, model: str, max_tokens: int = 2048) -> Arm:

    def build(case: Case) -> Topology:
        inst, resp = case.ground_truth, OllamaResponder(model, max_tokens=max_tokens)
        return _backend_topology(lambda: solve_on_host(inst, resp))

    return Arm(name=name, role=role, build=build)


def container_arm(
    name: str, role: str, *, model: str, max_steps: int = 8, max_tokens: int = 2048
) -> Arm:

    def build(case: Case) -> Topology:
        inst, resp = case.ground_truth, OllamaResponder(model, max_tokens=max_tokens)
        return _backend_topology(lambda: solve_in_container(inst, resp, max_steps=max_steps))

    return Arm(name=name, role=role, build=build)


def container_solve_and_grade_arm(
    name: str,
    role: str,
    *,
    model: str,
    report_root: Any,
    dataset_name: str,
    model_name: str = "substrate",
    grade_timeout_seconds: int = 1800,
    max_steps: int = 8,
    max_tokens: int = 2048,
    split: str = "test",
    namespace: str = "swebench",
) -> Arm:

    def build(case: Case) -> Topology:
        inst = case.ground_truth
        resp = OllamaResponder(model, max_tokens=max_tokens)
        instance_id = str(inst["instance_id"]) if isinstance(inst, dict) else str(inst)
        return _backend_topology_with_grade(
            lambda: solve_in_container(inst, resp, max_steps=max_steps),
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


def _build_solver_arm_from_payload(
    case: Case,
    models: Sequence[str],
    *,
    n: int,
    max_rounds: int,
    max_tokens: int,
    gates: SemaphorePool,
    repro_k: int = 1,
) -> Topology:
    inst = case.ground_truth
    ok, reason = firewall_check(inst)
    if not ok:
        raise FirewallViolation(str(inst.get("instance_id", "?")), reason)
    payload = cast(PreparedPayload, case.payload)
    if "base_checkout" not in payload:
        raise ValueError(
            f"matrix arm on case {case.case_id!r}: `case.payload` is empty. Cases fed into a "
            " matrix arm must go through `prepare_swebench_case` upstream so the "
            "PreparedPayload is populated (image, spec, regression_files, passed_at_base, ...)."
        )
    _ = repro_k
    quota = ollama_quota_from_environment()
    responders: list[Responder] = [
        wrap_ollama(models[i % len(models)], quota, max_tokens, gates) for i in range(n)
    ]
    return swebench_repair_topology(
        responders=responders,
        base_checkout=str(payload["base_checkout"]),
        issue=str(payload["issue"]),
        repo_skeleton=str(payload["repo_skeleton"]),
        known_files=set(payload["known_files"]),
        n=n,
        max_rounds=max_rounds,
    )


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
    pool = gates if gates is not None else SemaphorePool()

    def build(case: Case) -> Topology:
        return _build_solver_arm_from_payload(
            case,
            list(models),
            n=n,
            max_rounds=max_rounds,
            max_tokens=max_tokens,
            gates=pool,
            repro_k=repro_k,
        )

    return Arm(name=name, role=role, build=build)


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
        Case(case_id=safe_case_id(inst["instance_id"]), payload={}, ground_truth=inst)
        for inst in instances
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
    "container_arm",
    "host_arm",
    "swebench_matrix_suite",
    "swebench_repair_arm",
]
