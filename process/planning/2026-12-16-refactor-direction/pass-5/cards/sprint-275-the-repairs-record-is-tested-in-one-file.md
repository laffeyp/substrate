---
id: 275
status: pending
phase: 5
pass_kind: functional
---

# Sprint 275 — the repair's record is tested in one file

## scope

The tests of the repair's CI configuration and its committed record stand in one file, `test_ci_configuration.py`. The record is compared with a fresh run by itself: the map from old names to new goes, because the record holds the new names.

## prerequisites

- 273 (writes the configuration)
- 274 (writes the class, and the two tests that `test_swebench_repair_topology_dual_mode.py` held)

## context_files

- `../standards/python-form.md`, rules 10, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/solver/test_bundled_swebench_repair.py`
- `research/tests/swebench/solver/test_swebench_repair_declared_384.py`
- `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `research/tests/swebench/solver/name_map_swebench_repair_384.json`
- `research/swebench/solver/ci_configuration.py`

## signal contract

### Emits

- none — tests only

### Consumes

- the files under `context_files`

### Invariants

- The committed record is compared with a fresh run, field for field, and three runs are compared with each other.

## artifact contract

### Files created

- `research/tests/swebench/solver/test_ci_configuration.py`, by `git mv` from `test_bundled_swebench_repair.py`

### Files modified

- three files go: `test_swebench_repair_declared_384.py`, `test_swebench_repair_topology_dual_mode.py` and `name_map_swebench_repair_384.json`

### Edits

1. From the root of the repository:

```
git mv research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_ci_configuration.py
git rm -q research/tests/swebench/solver/test_swebench_repair_declared_384.py research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py research/tests/swebench/solver/name_map_swebench_repair_384.json
```

2. **`research/tests/swebench/solver/test_ci_configuration.py`**, the whole file. New:

```python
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
```

### Content assertions

- `sh -c 'test -z "$(git ls-files research/tests | grep -E "_384|dual_mode|bundled")"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/swebench/solver` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver` returns 0

## observation contract

The repair is run four times, and its records compared with each other and with the committed one.

## rules

- 10: the file is named for the module it tests.
- 12: `test_responders_none_defaults_to_deterministic` and `test_responders_explicit_list_still_works` ran the repair as `test_swebench_solver.py` does; both are cases there since card 274.

## done criteria

Every assertion of the three old files stands in `test_ci_configuration.py` or `test_swebench_solver.py`.

## notes

The map named seven bodies by what they were called before the committed record was last written. Today's record holds the names of today's bodies, and `scripts/diff_regenerated_records.py` compares the two without a map.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Three test files of one configuration become one, one concept.
