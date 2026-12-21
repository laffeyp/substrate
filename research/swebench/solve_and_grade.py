# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The solve-and-grade topology: the swebench solver plus a grade producer on its SelectedPatch."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from research.swebench.grade_producer import grade_piece
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.records import GradeResult
from substrate import Topology, any_of, quiescence, threshold_count
from substrate_language_models.model_call import Responder


class SwebenchSolveAndGrade(Topology):
    def __init__(
        self,
        *,
        responders: Sequence[Responder] | None = None,
        base_checkout: str,
        issue: str,
        repo_skeleton: str,
        known_files: set[str],
        instance_id: str,
        dataset_name: str,
        model_name: str,
        run_id: str,
        report_dir: Path | str,
        grade_timeout_seconds: int,
        split: str = "test",
        namespace: str = "swebench",
        n: int = 3,
        max_rounds: int = 2,
        top_k: int = 5,
        firewall_instance: Mapping[str, Any] | None = None,
    ) -> None:
        repair = SwebenchRepair(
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
            producers=(grader,),
            triggers=(grade,),
            initial=repair.initial,
            termination=any_of(threshold_count(GradeResult.__name__, 1), quiescence()),
            includes=(repair,),
        )


__all__ = ["SwebenchSolveAndGrade"]
