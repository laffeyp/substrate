# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the CI configuration of the SWE-bench repair against its committed record and reruns."""

from __future__ import annotations

from pathlib import Path

import pytest

from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.ci_configuration import swebench_repair_ci
from substrate import all_divergences, read_record
from substrate.event.kinds import PRODUCER_STARTED, RUN_FINALISED, RUN_STARTED


@pytest.fixture
def committed(research_root: Path) -> Path:
    return research_root / "swebench" / "solver" / "records" / "ci_mode.record"


def test_the_fixture_is_made_where_the_environment_says(monkeypatch, tmp_path):
    monkeypatch.setenv("SUBSTRATE_CI_FIXTURE_ROOT", str(tmp_path))

    assert isinstance(swebench_repair_ci(), SwebenchRepair)

    assert (tmp_path / "swebench_repair" / "m.py").read_text() == "def f(x):\n    return x\n"
    assert (tmp_path / "swebench_repair" / ".git").is_dir()


def test_the_repair_holds_the_rounds_between_its_own_producers():
    repair = swebench_repair_ci()

    assert [initial.producer.kind for initial in repair.initial] == ["localizer"]
    assert [producer.kind for producer in repair.producers] == [
        "localizer",
        "seeder",
        "drafter",
        "validator",
        "judge",
        "selector",
        "outcome",
    ]


def test_the_committed_record_tells_a_whole_run(committed):
    kinds = {frame["kind"] for frame in read_record(committed)}

    assert {RUN_STARTED, RUN_FINALISED, "Candidate", "Verdict", "RepairSummary"} <= kinds


async def test_a_fresh_run_writes_the_committed_record(tmp_path, committed):
    await swebench_repair_ci().run(tmp_path / "run")

    started = {
        frame["payload"]["producer"]["kind"]
        for frame in read_record(tmp_path / "run")
        if frame["kind"] == PRODUCER_STARTED
    }
    assert started == {"localizer", "seeder", "drafter", "validator", "judge", "outcome"}
    assert all_divergences(committed, tmp_path / "run") == []


async def test_every_run_records_the_slots_in_the_same_order(tmp_path):
    records = [tmp_path / f"run{number}" for number in range(3)]
    for record in records:
        await swebench_repair_ci().run(record)

    assert all_divergences(records[0], records[1]) == []
    assert all_divergences(records[0], records[2]) == []
