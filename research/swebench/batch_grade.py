# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench batch grade: every cell's patch graded in one harness call after the sweep."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any, NamedTuple

from research.swebench.harness import evaluate_predictions
from research.swebench.oracles import model_patch_from_record
from research.swebench.predictions import DEFAULT_MODEL_NAME, make_prediction, read_resolved
from research.swebench.workspace import without_graded_tests
from substrate import read_record
from substrate.exceptions import RecordGapError
from substrate.record.exceptions import RecordIncompleteError


class _PatchedCell(NamedTuple):
    name: str
    instance_id: str
    patch: str

    def model_name(self, prefix: str) -> str:
        return f"{prefix}--{self.name}"


def batch_grade_from_records(
    records_dir: Path | str,
    instances_by_case_id: Mapping[str, Mapping[str, Any]],
    *,
    report_dir: Path | str,
    dataset_name: str,
    model_name: str = DEFAULT_MODEL_NAME,
    run_id: str,
    max_workers: int = 8,
    namespace: str = "swebench",
    timeout: int = 1800,
) -> dict[str, bool]:
    reports = Path(report_dir)
    reports.mkdir(parents=True, exist_ok=True)
    cells = _patched_cells(Path(records_dir), instances_by_case_id)
    if not cells:
        return {}
    evaluate_predictions(
        [
            make_prediction(cell.instance_id, cell.patch, model_name=cell.model_name(model_name))
            for cell in cells
        ],
        dataset_name=dataset_name,
        run_id=run_id,
        instance_ids=sorted({cell.instance_id for cell in cells}),
        report_dir=reports,
        max_workers=max_workers,
        timeout=timeout,
        namespace=namespace,
    )
    return {
        cell.name: _is_resolved(reports, run_id, cell.model_name(model_name), cell.instance_id)
        for cell in cells
    }


def _patched_cells(
    records_dir: Path, instances: Mapping[str, Mapping[str, Any]]
) -> list[_PatchedCell]:
    cells: list[_PatchedCell] = []
    for folder in sorted(records_dir.iterdir()):
        instance = instances.get(_case_id_of(folder), {})
        instance_id = str(instance.get("instance_id", ""))
        if not instance_id:
            continue
        patch = _patch_of(folder, str(instance.get("test_patch", "")))
        if patch.strip():
            cells.append(_PatchedCell(folder.name, instance_id, patch))
    return cells


def _case_id_of(folder: Path) -> str:
    parts = folder.name.split("__")
    return parts[1] if folder.is_dir() and len(parts) >= 3 else ""


def _patch_of(record: Path, test_patch: str) -> str:
    try:
        patch = model_patch_from_record(list(read_record(record)))
    except (RecordIncompleteError, RecordGapError) as error:
        print(
            f"batch_grade_from_records: skipping {record}: {type(error).__name__}: {error}",
            file=sys.stderr,
        )
        return ""
    return without_graded_tests(patch, test_patch) if test_patch else patch


def _is_resolved(report_dir: Path, run_id: str, model_name: str, instance_id: str) -> bool:
    try:
        return read_resolved(report_dir, run_id, model_name, instance_id)
    except FileNotFoundError:
        return False


__all__ = [
    "batch_grade_from_records",
]
