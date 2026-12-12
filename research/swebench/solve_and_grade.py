# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The solve-and-grade topology: the swebench solver plus a grade producer on its SelectedPatch.

An evaluation composition, so it lives in assay with the grade producer it adds (it sat in `topologies/swebench_solver`, which then imported assay while assay imported the solver,
a package cycle).
"""

from __future__ import annotations

from typing import Any

from research.swebench.solver.assemble import swebench_repair_topology
from substrate import Topology, any_of, quiescence, threshold_count
from substrate.agents.model_call import Responder


def swebench_solve_and_grade_topology(
    *,
    responders: list[Responder] | None = None,
    base_checkout: str,
    issue: str,
    repo_skeleton: str,
    known_files: set[str],
    instance_id: str,
    dataset_name: str,
    model_name: str,
    run_id: str,
    report_dir: Any,
    grade_timeout_seconds: int,
    split: str = "test",
    namespace: str = "swebench",
    n: int = 3,
    max_rounds: int = 2,
    top_k: int = 5,
    firewall_instance: Any = None,
) -> Topology:
    """Sprint 196 (roadmap v2 S6, part 2 of 2): the solve-and-grade topology. Wraps
    `swebench_repair_topology` (which emits `SelectedPatch` after the best-of-N + correction
    loop) and adds a grade producer triggered on `SelectedPatch`. The producer calls
    `run_swebench_one` via `grade_producer_factory` and emits `GradeResult` — the topology
    terminates on `GradeResult` (not `RepairSummary`), so the cell's record carries the
    full solve-through-grade path with one terminal event the oracle projects off.

    The `SwebenchLogProjectionOracle` at `assay/swebench.py::swebench_log_projection_oracle`
    reads the `GradeResult` and returns a `Result` with `replayable=True` for the audit —
    the AUDIT of the grade re-derives from the record deterministically. The GRADE ITSELF
    (pytest inside Docker) remains non-deterministic per the roadmap v2 § "Consequences"
    audit-vs-grade distinction (Sprint 181 correction).

    Every existing arm helper that wires `swebench_repair_topology` remains unchanged; this
    is a new topology consumers opt into. Sprint 196 also lands `swebench_log_projection_oracle`
    in `assay/swebench.py` — the oracle side of the projection.

    Stage 5 (group 6): composed as a frozen `Topology`. The repair `Topology` is taken as a
    `Fragment` (its producers/views/triggers, minus its own initial + `RepairSummary` termination),
    the shared `grade_piece` adds the `grader` Producer + `grade` Trigger, and the composing Topology
    keeps the repair run-start Initial and sets the `GradeResult | quiescence` termination. The
    overriding termination that the builder set after `build_repair(b)` is now just this one
    terminal — `as_fragment()` drops the repair topology's `RepairSummary` terminal. The same
    reasoning holds: `RepairSummary` lands on the same `SelectedPatch` that triggers the grader, so a
    `RepairSummary` terminal would race-cancel the grade; `GradeResult` is the post-solve terminal and
    `quiescence` catches the Exhausted path where no `SelectedPatch` was ever emitted."""
    from research.swebench.grade_producer import grade_piece

    repair = swebench_repair_topology(
        responders=responders,
        base_checkout=base_checkout,
        issue=issue,
        repo_skeleton=repo_skeleton,
        known_files=known_files,
        n=n,
        max_rounds=max_rounds,
        top_k=top_k,
        firewall_instance=firewall_instance,
    )
    frag = repair.as_fragment()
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
        producers=(*frag.producers, grader),
        views=frag.views,
        triggers=(*frag.triggers, grade),
        routes=frag.routes,
        initial=repair.initial,
        termination=any_of(
            threshold_count("GradeResult", 1),
            quiescence(),
        ),
    )


__all__ = ["swebench_solve_and_grade_topology"]
