# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench batch grade: every cell's patch graded in one harness call after the sweep."""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from research.swebench.oracles import model_patch_from_record
from research.swebench.predictions import (
    DEFAULT_MODEL_NAME,
    KEY_INSTANCE_ID,
    KEY_MODEL,
    KEY_PREDICTION,
    read_resolved,
    verify_constants,
    write_predictions,
)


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
    """ENV-GATED (Docker). Batch grade every cell's patch in ONE `run_swebench` call. Walks
    `records_dir/<arm>__<case>__t<trial>/`, extracts each cell's `SelectedPatch.model_patch`,
    drops graded-test edits per `test_patch`, builds one predictions file keyed by a synthetic
    per-cell instance_id (see below), fires the harness with `max_workers`, reads back the
    per-cell `resolved` bool.

    KEY: the harness keys reports by `instance_id`. Multiple cells for the same instance_id
    (trials + arms) would collide. We disambiguate via the swebench `model_name_or_path` field —
    each cell gets a unique `model_name_or_path = f"{model_name}--{cell_dir_name}"`, and the
    report dir is per-cell too. That way reports don't stomp.

    Returns `{cell_dir_name -> resolved}` for every cell that produced a non-empty patch.
    Cells with no patch aren't invoked (the placeholder Result from
    SwebenchExtractOnlyOracle already carries `passed=False` for those).
    """
    from substrate import RecordGapError, RecordIncompleteError, read_record

    records_dir = Path(records_dir)
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)

    predictions: list[Mapping[str, str]] = []
    cell_to_instance: dict[str, str] = {}
    for cell_dir in sorted(records_dir.iterdir()):
        if not cell_dir.is_dir() or "__" not in cell_dir.name:
            continue
        # cell_dir.name = "{arm}__{case_id}__t{trial}"; case_id has "_1776_" in place of "__"
        parts = cell_dir.name.split("__")
        if len(parts) < 3:
            continue
        case_id = parts[1]
        instance_meta = instances_by_case_id.get(case_id)
        if not instance_meta:
            continue
        instance_id = str(instance_meta.get("instance_id", ""))
        if not instance_id:
            continue
        try:
            events = list(read_record(cell_dir))
        except (RecordIncompleteError, RecordGapError) as exc:
            # Sprint 171 (F11): narrowed from `Exception` to the two typed record errors
            # that are legitimately silent here — a torn tail (RecordIncompleteError) or a
            # sequence gap (RecordGapError) means this cell's record can't be read cleanly;
            # skip and continue. Any other exception (disk-full, permission, a real bug in
            # read_record) surfaces so the batch grader does not silently under-count.
            import sys

            print(
                f"batch_grade_from_records: skipping {cell_dir}: {type(exc).__name__}: {exc}",
                file=sys.stderr,
            )
            continue
        patch = model_patch_from_record(events)
        if not patch.strip():
            continue
        # graded-test-file filter (same discipline as the sync oracle).
        tp = instance_meta.get("test_patch", "")
        if tp:
            from research.swebench.workspace import filter_diff, graded_test_files

            patch = filter_diff(patch, drop_files=frozenset(graded_test_files(str(tp))))
            if not patch.strip():
                continue
        # per-cell model_name_or_path disambiguates same-instance trial + arm collisions in the
        # harness report layout.
        cell_model = f"{model_name}--{cell_dir.name}"
        predictions.append(
            {
                KEY_INSTANCE_ID: instance_id,
                KEY_MODEL: cell_model,
                KEY_PREDICTION: patch,
            }
        )
        cell_to_instance[cell_dir.name] = instance_id

    if not predictions:
        return {}

    import contextlib

    verify_constants()
    preds_path = write_predictions(predictions, report_dir / f"preds_{run_id}.jsonl")

    from swebench.harness import run_evaluation  # lazy, env-gated

    # Sprint 246a: chdir into `report_dir` for the same reason as the
    # single-cell path above — pin the harness's cwd-writes into the
    # controlled directory, not repo root.
    with contextlib.chdir(report_dir):
        run_evaluation.main(
            dataset_name=dataset_name,
            split="test",
            instance_ids=sorted({p[KEY_INSTANCE_ID] for p in predictions}),
            predictions_path=str(preds_path),
            max_workers=max_workers,
            force_rebuild=False,
            cache_level="env",
            clean=False,
            open_file_limit=4096,
            run_id=run_id,
            timeout=timeout,
            namespace=namespace,
            rewrite_reports=False,
            modal=False,
            report_dir=str(report_dir),
        )

    # Read per-cell resolved from the harness reports. The harness writes one report.json per
    # `{model}/{instance_id}/report.json` — the per-cell model_name in each prediction row is
    # what disambiguates trials + arms of the same instance_id.
    out: dict[str, bool] = {}
    for cell_name, instance_id in cell_to_instance.items():
        cell_model = f"{model_name}--{cell_name}"
        try:
            resolved = read_resolved(report_dir, run_id, cell_model, instance_id)
        except FileNotFoundError:
            resolved = False
        out[cell_name] = resolved
    return out


__all__ = [
    "batch_grade_from_records",
]
