# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench Arms over a prepared Case payload.

THE ARM CONTRACT: a topology is a valid SWE-bench Arm iff `build(case)` returns a topology that emits a
`SelectedPatch` carrying its model_patch (what `model_patch_from_record` reads). The pipeline arm built
here (`swebench_solver_arm`) does; other topologies (a tool agent, an ensemble) provide their own arm
builder over the same payload.
"""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from research.assay.suite import Arm, Case, Topology
from research.swebench.suite import PreparedPayload, safe_case_id
from substrate.agents.rate_limit import SemaphorePool


def solver_topology_from_payload(
    payload: PreparedPayload,
    responders: list[Any],
    *,
    n: int,
    max_rounds: int,
    repro_k: int = 1,
) -> Topology:
    """Sprint 199c (roadmap v2 S7b close): reconstruct the light `swebench_repair_topology`
    for a prepared Case payload — localize + best-of-N repair + emit the first patch that
    applied. The harness grades.

    Pre-Sprint-199c this function built the heavy retired solver topology (in-topology
    `select_exec` + reproduction planner), since removed. That path duplicated
    the grader's work in-topology, doubled per-cell Docker minutes, and produced the 517-silent-
    fails shape the 2026-08-10 postmortem records. Sprint 199b retired the matrix-arm opt-in
    (`include_test_selection=True`); Sprint 199c migrates the last live callers (`swebench_solver_arm`
    and `scripts/assay_swebench_run.py`) to the light topology. `repro_k` is preserved in the
    signature for source-compat with pre-migration callers but is ignored — the light topology
    does not run reproductions in-topology; the harness re-runs FAIL_TO_PASS + PASS_TO_PASS.
    """
    from research.swebench.solver.assemble import swebench_repair_topology

    _ = repro_k  # accepted but unused; the light topology does not run reproductions in-topology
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
    """A repair Arm over the given producer models. `build(case)` wires the light
    `swebench_repair_topology` from the prepared payload with one rate-limit-wrapped
    Ollama responder per slot. `n` defaults to len(models).

    Sprint 199c (roadmap v2 S7b close): migrated off the heavy
    retired solver topology — the topology's job is producing a
    candidate patch, not grading it. Same wire-shape and Arm contract as Sprint 199b's
    matrix-mode arms; the harness grades.
    """
    slots = n if n is not None else len(models)
    # One pool per arm factory unless the caller passes one `gates` for every arm in the run.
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


def _repair_and_grade_topology_from_payload(
    payload: PreparedPayload,
    responders: list[Any],
    *,
    n: int,
    max_rounds: int,
    dataset_name: str,
    model_name: str,
    run_id: str,
    report_dir: Any,
    grade_timeout_seconds: int,
    split: str = "test",
    namespace: str = "swebench",
) -> Topology:
    """Sprint 197 (roadmap v2 S6 consumer): reconstruct `swebench_solve_and_grade_topology` for a
    prepared Case payload. Same Adapter contract as `solver_topology_from_payload`, but the
    topology emits `GradeResult` on the cell's record; the paired `swebench_log_projection_oracle`
    reads it off. `instance_id` comes from the payload's `image` (which encodes it) — the
    payload's `image` is deterministic per instance_id via `instance_image`."""
    from research.swebench.solve_and_grade import swebench_solve_and_grade_topology

    # Extract instance_id from the image string (`swebench.eval.<arch>.<instance>.<hash>`).
    # the payload doesn't carry instance_id directly; it's on the Case's
    # `ground_truth`. Callers pass instance_id explicitly via the Arm's build closure.
    return swebench_solve_and_grade_topology(
        responders=responders,
        base_checkout=str(payload["base_checkout"]),
        issue=str(payload["issue"]),
        repo_skeleton=str(payload["repo_skeleton"]),
        known_files=set(payload["known_files"]),
        instance_id=run_id,  # caller passes instance_id-derived run_id (see arm helper)
        dataset_name=dataset_name,
        model_name=model_name,
        run_id=run_id,
        report_dir=report_dir,
        grade_timeout_seconds=grade_timeout_seconds,
        split=split,
        namespace=namespace,
        n=n,
        max_rounds=max_rounds,
    )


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
    """Sprint 197 (roadmap v2 S6 consumer): an Arm whose `build(case)` returns
    `swebench_solve_and_grade_topology`. Grade emits `GradeResult` on the cell's record;
    paired with `swebench_log_projection_oracle` in `swebench_solve_and_grade_suite`.

    Same responder + rate-limit wiring as `swebench_solver_arm`. `run_id` derives
    from the case's instance_id (via ground_truth) so the harness call inside the grade
    producer uses a deterministic run_id per (arm, case).
    """
    slots = n if n is not None else len(models)
    # One pool per arm factory unless the caller passes one `gates` for every arm in the run.
    pool = gates if gates is not None else SemaphorePool()

    def build(case: Case) -> Topology:
        from research.swebench.matrix import ollama_quota_from_environment, wrap_ollama

        quota = ollama_quota_from_environment()
        responders = [
            wrap_ollama(models[i % len(models)], quota, max_tokens, pool) for i in range(slots)
        ]
        payload = cast(PreparedPayload, case.payload)
        # instance_id comes from ground_truth (the raw swebench instance dict); the run_id
        # binds (arm, instance) so parallel grades don't collide on the same report_dir path.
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
