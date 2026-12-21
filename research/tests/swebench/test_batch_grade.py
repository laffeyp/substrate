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
