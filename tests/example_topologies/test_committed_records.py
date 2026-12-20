# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that every example has a committed record, and that a fresh run still writes it."""

from importlib import import_module
from pathlib import Path

import pytest

import example_topologies
from substrate import all_divergences, read_record
from substrate_testing.time_budget import NO_BUDGET_US
from substrate.topology.runtime import BUDGET_US

EXAMPLES = Path(example_topologies.__file__).parent
RUNNABLE = sorted(path.parent.name for path in EXAMPLES.glob("*/__main__.py"))


def _records(folder):
    return sorted(record.name for record in folder.glob("*.record"))


def _frames_at_the_usual_budget(record):
    frames = list(read_record(record))
    frames[0]["payload"]["config"]["budget_us"] = BUDGET_US
    return frames


@pytest.mark.parametrize("name", RUNNABLE)
def test_an_example_has_a_committed_record(name):
    assert "ci_mode.record" in _records(EXAMPLES / name / "records")


@pytest.mark.timeout(60)
@pytest.mark.parametrize("name", RUNNABLE)
async def test_a_fresh_run_writes_the_committed_records(name, tmp_path):
    configuration = import_module(f"example_topologies.{name}.ci_configuration")

    for key, run in configuration.RUNS.items():
        await run(tmp_path / f"{key}.record", budget_us=NO_BUDGET_US)

    assert _records(tmp_path) == _records(configuration.RECORDS)
    for record in _records(tmp_path):
        fresh = _frames_at_the_usual_budget(tmp_path / record)
        committed = _frames_at_the_usual_budget(configuration.RECORDS / record)
        assert all_divergences(fresh, committed) == [], record
