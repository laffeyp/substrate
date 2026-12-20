# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench Arms over a prepared Case payload.

THE ARM CONTRACT: a topology is a valid SWE-bench Arm iff `build(case)` returns a topology that
emits a `SelectedPatch` carrying its model_patch (what `model_patch_from_record` reads). The
pipeline arm built here (`swebench_solver_arm`) does; other topologies (a tool agent, an ensemble)
provide their own arm builder over the same payload.
"""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from research.assay.suite import Arm, Case, Topology
from research.swebench.suite import PreparedPayload, safe_case_id
from substrate_language_models.rate_limit import SemaphorePool


def solver_topology_from_payload(
    payload: PreparedPayload,
    responders: list[Any],
    *,
    n: int,
    max_rounds: int,
    repro_k: int = 1,
) -> Topology:
    from research.swebench.solver.assemble import swebench_repair_topology

    _ = repro_k
    return swebench_repair_topology(
        responders=responders,
        base_checkout=str(payload["base_checkout"]),
        issue=str(payload["issue"]),
        repo_skeleton=str(payload["repo_skeleton"]),
        known_files=set(payload["known_files"]),
        n=n,
        max_rounds=max_rounds,
    )


def swebench_solver_arm(
    name: str,
    role: str,
    *,
    models: Sequence[str],
    n: int | None = None,
    max_rounds: int = 2,
    max_tokens: int = 2048,
    gates: SemaphorePool | None = None,
) -> Arm:
    slots = n if n is not None else len(models)
    pool = gates if gates is not None else SemaphorePool()

    def build(case: Case) -> Topology:
        from research.swebench.matrix import ollama_quota_from_environment, wrap_ollama

        quota = ollama_quota_from_environment()
        responders = [
            wrap_ollama(models[i % len(models)], quota, max_tokens, pool) for i in range(slots)
        ]
        payload = cast(PreparedPayload, case.payload)
        return solver_topology_from_payload(payload, responders, n=slots, max_rounds=max_rounds)

    return Arm(name=name, role=role, build=build)


def swebench_solve_and_grade_arm(
    name: str,
    role: str,
    *,
    models: Sequence[str],
    report_root: Path | str,
    dataset_name: str,
    model_name: str = "substrate",
    grade_timeout_seconds: int = 1800,
    n: int | None = None,
    max_rounds: int = 2,
    max_tokens: int = 2048,
    split: str = "test",
    namespace: str = "swebench",
    gates: SemaphorePool | None = None,
) -> Arm:
    slots = n if n is not None else len(models)
    pool = gates if gates is not None else SemaphorePool()

    def build(case: Case) -> Topology:
        from research.swebench.matrix import ollama_quota_from_environment, wrap_ollama

        quota = ollama_quota_from_environment()
        responders = [
            wrap_ollama(models[i % len(models)], quota, max_tokens, pool) for i in range(slots)
        ]
        payload = cast(PreparedPayload, case.payload)
        instance_id = (
            str(case.ground_truth["instance_id"])
            if isinstance(case.ground_truth, Mapping)
            else str(case.ground_truth)
        )
        run_id = f"{name}-{safe_case_id(instance_id)}"
        from research.swebench.solve_and_grade import swebench_solve_and_grade_topology

        return swebench_solve_and_grade_topology(
            responders=responders,
            base_checkout=str(payload["base_checkout"]),
            issue=str(payload["issue"]),
            repo_skeleton=str(payload["repo_skeleton"]),
            known_files=set(payload["known_files"]),
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=run_id,
            report_dir=Path(report_root),
            grade_timeout_seconds=grade_timeout_seconds,
            split=split,
            namespace=namespace,
            n=slots,
            max_rounds=max_rounds,
        )

    return Arm(name=name, role=role, build=build)


__all__ = [
    "solver_topology_from_payload",
    "swebench_solver_arm",
    "swebench_solve_and_grade_arm",
]
