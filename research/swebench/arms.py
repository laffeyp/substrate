# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench Arms over a prepared Case payload.

THE ARM CONTRACT: a topology is a valid SWE-bench Arm iff `build(case)` returns a topology that
emits a `SelectedPatch` carrying its model_patch (what `model_patch_from_record` reads). The
pipeline arm built here (`swebench_solver_arm`) does; other topologies (a tool agent, an ensemble)
provide their own arm builder over the same payload.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import cast

from research.assay.suite import Arm, Case, Topology
from research.swebench.matrix import ollama_responders, repair_from_payload
from research.swebench.solve_and_grade import SwebenchSolveAndGrade
from research.swebench.suite import PreparedPayload, safe_case_id
from research.swebench.utils import instance_id_of
from substrate_language_models.model_call import Responder
from substrate_language_models.rate_limit import SemaphorePool


def solver_topology_from_payload(
    payload: PreparedPayload,
    responders: Sequence[Responder],
    *,
    n: int,
    max_rounds: int,
    repro_k: int = 1,
) -> Topology:
    return repair_from_payload(payload, responders, n=n, max_rounds=max_rounds)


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
    slots = len(models) if n is None else n
    pool = SemaphorePool() if gates is None else gates

    def build(case: Case) -> Topology:
        payload = cast(PreparedPayload, case.payload)
        responders = ollama_responders(models, slots, max_tokens=max_tokens, gates=pool)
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
    slots = len(models) if n is None else n
    pool = SemaphorePool() if gates is None else gates

    def build(case: Case) -> Topology:
        payload = cast(PreparedPayload, case.payload)
        instance_id = instance_id_of(case.ground_truth)
        return SwebenchSolveAndGrade(
            responders=ollama_responders(models, slots, max_tokens=max_tokens, gates=pool),
            base_checkout=payload["base_checkout"],
            issue=payload["issue"],
            repo_skeleton=payload["repo_skeleton"],
            known_files=set(payload["known_files"]),
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=f"{name}-{safe_case_id(instance_id)}",
            report_dir=report_root,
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
