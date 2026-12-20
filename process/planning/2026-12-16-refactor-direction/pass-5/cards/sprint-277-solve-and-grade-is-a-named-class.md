---
id: 277
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 277 — solve-and-grade is a named class

## scope

`swebench_solve_and_grade_topology` becomes the class `SwebenchSolveAndGrade(Topology)`, with every parameter the function takes. Its caller calls the class.

## prerequisites

- 262 (writes the fixture `git_repository`)
- 269 (changes the oracle these tests read)
- 274 (writes `SwebenchRepair`)
- 276 (changes `grade_producer.py`)

## context_files

- `../standards/python-form.md`, rules 15, 16 and 21
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `research/swebench/solve_and_grade.py`, as card 274 leaves it
- `research/swebench/arms.py`, its one call
- `research/tests/swebench/test_solve_and_grade_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function takes seventeen parameters, all by name, and the class has every one, with the same defaults.
- It includes the repair, adds the Producer `grader` and the Trigger `grade`, starts the repair's localizer, and ends on a `GradeResult` or when nothing is left to do.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solve_and_grade.py`
- `research/tests/swebench/test_solve_and_grade_topology.py`
- `research/swebench/arms.py`, by the command of step 2

### Edits

1. **`research/swebench/solve_and_grade.py`**, the whole file. New:

```python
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
```

2. The caller, from the root of the repository:

```
git grep -lz 'swebench_solve_and_grade_topology' -- research |
  xargs -0 perl -pi -e 's/\bswebench_solve_and_grade_topology\b/SwebenchSolveAndGrade/g'
git diff HEAD --name-only -z --diff-filter=AM -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

3. **`research/tests/swebench/test_solve_and_grade_topology.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the solve-and-grade topology and the log-projection oracle that reads its GradeResult."""

from __future__ import annotations

import pytest

from research.assay.oracle import LOG_PROJECTION
from research.swebench.oracles import swebench_log_projection_oracle
from research.swebench.solve_and_grade import SwebenchSolveAndGrade
from research.swebench.solver.records import GradeResult, RepairSummary, SelectedPatch
from substrate import read_record
from substrate_assays.assay_format import Verdict


@pytest.fixture
def solve_and_grade(git_repository, tmp_path) -> SwebenchSolveAndGrade:
    return SwebenchSolveAndGrade(
        base_checkout=str(git_repository({"m.py": b"def f(x):\n    return x\n"})),
        issue="off by one",
        repo_skeleton="m.py\n",
        known_files={"m.py"},
        instance_id="test__instance",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="test-model",
        run_id="test-run",
        report_dir=tmp_path / "reports",
        grade_timeout_seconds=60,
        n=1,
        max_rounds=1,
    )


def _graded(payload):
    record = [
        {"kind": "substrate.RunStarted", "payload": {}},
        {"kind": "GradeResult", "payload": payload},
        {"kind": "substrate.RunFinalised", "payload": {}},
    ]
    truth = {"instance_id": "test__instance", "patch": "diff --git"}
    return swebench_log_projection_oracle().grade(record, truth)


def test_the_topology_grades_what_the_repair_selects(solve_and_grade):
    (grade,) = [trigger for trigger in solve_and_grade.triggers if trigger.id == "grade"]

    assert grade.on is SelectedPatch
    assert grade.start.kind == "grader"
    assert grade.start.emits == (GradeResult,)
    assert "GradeResult" in solve_and_grade.termination_policy.name


async def test_a_repair_that_selects_nothing_ends_without_a_grade(solve_and_grade, tmp_path):
    await solve_and_grade.run(tmp_path / "run")

    kinds = {frame["kind"] for frame in read_record(tmp_path / "run")}
    assert RepairSummary.__name__ in kinds
    assert GradeResult.__name__ not in kinds


def test_log_projection_oracle_reads_grade_result_pass():
    result = _graded({"instance_id": "test__instance", "verdict": "pass", "reason": ""})

    assert result.verdict is Verdict.PASS
    assert result.score == 1.0
    assert result.oracle_class == LOG_PROJECTION
    assert result.replayable is True
    assert result.reason == ""


def test_log_projection_oracle_reads_grade_result_fail_with_reason():
    result = _graded(
        {"instance_id": "test__instance", "verdict": "no_verdict", "reason": "timed_out"}
    )

    assert result.verdict is Verdict.NO_VERDICT
    assert result.score == 0.0
    assert result.reason == "timed_out"
    assert "reason=timed_out" in result.detail


def test_log_projection_oracle_gives_no_verdict_for_a_word_it_does_not_know():
    result = _graded({"instance_id": "test__instance", "verdict": "maybe", "reason": ""})

    assert result.verdict is Verdict.NO_VERDICT
    assert "grade verdict=maybe" in result.detail


def test_log_projection_oracle_no_grade_result_returns_fail():
    record = [
        {"kind": "substrate.RunStarted", "payload": {}},
        {"kind": "RepairSummary", "payload": {"outcome": "no_localization"}},
        {"kind": "substrate.RunFinalised", "payload": {}},
    ]
    truth = {"instance_id": "test__instance", "patch": ""}

    result = swebench_log_projection_oracle().grade(record, truth)

    assert result.verdict is Verdict.FAIL
    assert result.score == 0.0
    assert "no GradeResult on record" in result.detail
    assert result.replayable is True
```

### Content assertions

- `sh -c '! git grep -n "swebench_solve_and_grade_topology" -- research'`
- The class takes what the function took:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from research.swebench.solve_and_grade import SwebenchSolveAndGrade
taken = {name: given.default for name, given in inspect.signature(SwebenchSolveAndGrade).parameters.items()}
empty = inspect.Parameter.empty
assert taken == {"responders": None, "base_checkout": empty, "issue": empty, "repo_skeleton": empty,
                 "known_files": empty, "instance_id": empty, "dataset_name": empty, "model_name": empty,
                 "run_id": empty, "report_dir": empty, "grade_timeout_seconds": empty, "split": "test",
                 "namespace": "swebench", "n": 3, "max_rounds": 2, "top_k": 5, "firewall_instance": None}
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/solve_and_grade.py research/tests/swebench/test_solve_and_grade_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

The topology runs on a real git checkout with stand-in models, which select nothing, and its record shows no grade.

## rules

- 15: the class shows its own `__init__` and is built from a `SwebenchRepair`.
- 16: two parameters typed `Any` say what they take.
- 21: the topology is run, where the old test only built it.

## done criteria

`SwebenchSolveAndGrade` is the one name of the topology.

## notes

The name is the function's without the word `topology`. `test_solve_and_grade_topology_builds` asked that a `grader` is declared and emits `GradeResult`; the first test asks both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test and a rename made by one command, one concept.
