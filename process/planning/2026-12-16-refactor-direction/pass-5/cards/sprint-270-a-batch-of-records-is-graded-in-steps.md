---
id: 270
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 270 — a batch of records is graded in steps

## scope

`batch_grade_from_records` reads the patched cells of a folder, has the harness evaluate them, and reads each verdict, in three steps. It calls `evaluate_predictions` of `harness.py`, where it repeated that call. A test runs it, where none did.

## prerequisites

- 264 (writes `without_graded_tests`)
- 268 (writes `evaluate_predictions`)
- 269 (changes `oracles.py`, which gives `model_patch_from_record`)

## context_files

- `../standards/python-form.md`, rules 12, 14, 16 and 19
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/batch_grade.py`
- `research/swebench/harness.py`, as card 268 leaves it
- `research/swebench/predictions.py`, `research/swebench/workspace.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `batch_grade_from_records` keeps its parameters and their defaults, and gives the verdict of each cell it graded, by the name of the cell's folder.
- A folder that is no cell, a case that is not asked for, and a record with no patch are passed over in silence. A torn record is named on stderr and passed over.
- The report folder is made in every case. With no patch the harness is not called.
- Each cell is graded under a model name of its own, so two arms of one instance do not share a report.

## artifact contract

### Files created

- `research/tests/swebench/test_batch_grade.py`

### Files modified

- `research/swebench/batch_grade.py`

### Edits

1. **`research/swebench/batch_grade.py`**, the whole file. New:

```python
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
```

2. **`research/tests/swebench/test_batch_grade.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the patches of a folder of records are graded in one call of the harness."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

from research.swebench.batch_grade import batch_grade_from_records
from research.swebench.predictions import KEY_INSTANCE_ID, KEY_MODEL, KEY_PREDICTION
from research.swebench.solver.records import SelectedPatch
from substrate import Initial, Producer, Topology

_SOURCE = "diff --git a/src/app.py b/src/app.py\n--- a/src/app.py\n+++ b/src/app.py\n+y\n"
_TESTS = "diff --git a/tests/test_x.py b/tests/test_x.py\n--- a/tests/test_x.py\n+++ b/tests/test_x.py\n+z\n"
_INSTANCES = {"a_1776_a-1": {"instance_id": "a__a-1", "test_patch": _TESTS}}


async def _record_of(root: Path, model_patch: str) -> None:
    async def select(_given):
        yield SelectedPatch(slot=0, model_patch=model_patch, reason="test")

    selector = Producer(select, (SelectedPatch,), deterministic=True)
    await Topology(producers=(selector,), initial=(Initial(selector, None),)).run(root)


@pytest.fixture
def harness_calls(monkeypatch):
    calls = []

    def main(**options):
        predictions = [
            json.loads(line) for line in Path(options["predictions_path"]).read_text().splitlines()
        ]
        calls.append({**options, "predictions": predictions})
        folder = Path(options["report_dir"]) / options["run_id"]
        for prediction in predictions[:1]:
            report = folder / prediction[KEY_MODEL] / prediction[KEY_INSTANCE_ID] / "report.json"
            report.parent.mkdir(parents=True)
            report.write_text(json.dumps({prediction[KEY_INSTANCE_ID]: {"resolved": True}}))

    constants = ModuleType("swebench.harness.constants")
    constants.KEY_INSTANCE_ID = KEY_INSTANCE_ID
    constants.KEY_MODEL = KEY_MODEL
    constants.KEY_PREDICTION = KEY_PREDICTION
    run_evaluation = ModuleType("swebench.harness.run_evaluation")
    run_evaluation.main = main
    harness = ModuleType("swebench.harness")
    harness.constants = constants
    harness.run_evaluation = run_evaluation
    package = ModuleType("swebench")
    package.harness = harness
    for module in (package, harness, constants, run_evaluation):
        monkeypatch.setitem(sys.modules, module.__name__, module)
    return calls


def _graded(folder: Path) -> dict[str, bool]:
    return batch_grade_from_records(
        folder / "records",
        _INSTANCES,
        report_dir=folder / "grade",
        dataset_name="d",
        model_name="m",
        run_id="batch",
    )


async def test_each_patched_cell_gets_the_verdict_of_its_report(tmp_path, harness_calls):
    await _record_of(tmp_path / "records" / "one__a_1776_a-1__t0", _SOURCE + _TESTS)
    await _record_of(tmp_path / "records" / "two__a_1776_a-1__t0", _SOURCE)

    assert _graded(tmp_path) == {"one__a_1776_a-1__t0": True, "two__a_1776_a-1__t0": False}

    (call,) = harness_calls
    assert call["instance_ids"] == ["a__a-1"]
    assert [prediction[KEY_MODEL] for prediction in call["predictions"]] == [
        "m--one__a_1776_a-1__t0",
        "m--two__a_1776_a-1__t0",
    ]
    assert [prediction[KEY_PREDICTION] for prediction in call["predictions"]] == [_SOURCE, _SOURCE]


async def test_a_folder_with_nothing_to_grade_calls_no_harness(tmp_path, harness_calls):
    await _record_of(tmp_path / "records" / "one__a_1776_a-1__t0", "")
    await _record_of(tmp_path / "records" / "one__unasked__t0", _SOURCE)
    (tmp_path / "records" / "grade").mkdir()

    assert _graded(tmp_path) == {}
    assert harness_calls == []
    assert (tmp_path / "grade").is_dir()
```

### Content assertions

- `sh -c '! grep -nE "run_evaluation|^ +(from|import) " research/swebench/batch_grade.py'`
- `sh -c 'test "$(git grep -nF "run_evaluation.main(" -- research/swebench | wc -l)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/batch_grade.py research/tests/swebench/test_batch_grade.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/batch_grade.py research/tests/swebench/test_batch_grade.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/batch_grade.py research/tests/swebench/test_batch_grade.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_batch_grade.py research/tests/swebench/test_assay_swebench.py` returns 0

## observation contract

The tests record real runs, grade them with a stand-in for the installed harness, and read what it was asked.

## rules

- 12: `make_prediction`, `evaluate_predictions` and `without_graded_tests` do what the function wrote again.
- 14: one function of 100 lines becomes a reading of cells, a call and a reading of verdicts.
- 16: a cell to grade has a type, where two collections were kept in step.
- 19: the two errors of a torn record are caught around the read alone.

## done criteria

The batch grade is tested, and the harness is called inside this process in one place.

## notes

The stand-in replaces the package `swebench`, which is outside the project and not installed here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
