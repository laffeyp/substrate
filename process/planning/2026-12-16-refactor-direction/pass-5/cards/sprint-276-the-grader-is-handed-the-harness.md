---
id: 276
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 276 — the grader is handed the harness

## scope

The body of the `grader` Producer is handed the function that runs the harness, and reads its input by type. `grade_piece` keeps its parameters and makes that function. The tests give the body a grade, where they replaced a function of the module.

## prerequisites

- 013 (changes the imports of these files)
- 268 (writes `run_swebench_one` as this card calls it)

## context_files

- `../standards/python-form.md`, rules 14, 16, 18 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/grade_producer.py`
- `research/swebench/harness.py`, `research/swebench/solver/records.py`
- `research/tests/swebench/test_grade_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `grade_piece` takes what it takes today, by name, with the same defaults, and gives the Producer `grader` and the Trigger `grade`, which fires once.
- The body keeps its qualified name, `grade_producer_factory.<locals>.grade`, and the Trigger gives it the patch under the key `model_patch`.
- A `GradeResult` holds the instance, the word of the verdict and the reason.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/grade_producer.py`
- `research/tests/swebench/test_grade_producer.py`

### Edits

1. **`research/swebench/grade_producer.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Producer and Trigger that grade a SelectedPatch with the SWE-bench harness."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct, convert

from research.swebench.harness import HarnessOutcome, run_swebench_one
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Once, Producer, Trigger


class _GradeKind(StrEnum):
    GRADER = "grader"


class _GradeTrig(StrEnum):
    GRADE = "grade"


class _PatchToGrade(Struct, frozen=True):
    model_patch: str


def grade_producer_factory(
    instance_id: str, run_harness: Callable[[str], HarnessOutcome]
) -> Callable[[dict[str, object]], AsyncIterator[GradeResult]]:
    async def grade(given: dict[str, object]) -> AsyncIterator[GradeResult]:
        patch = convert(given, _PatchToGrade).model_patch
        outcome = await asyncio.to_thread(run_harness, patch)
        yield GradeResult(
            instance_id=instance_id, verdict=outcome.verdict.value, reason=outcome.reason
        )

    return grade


def grade_piece(
    *,
    instance_id: str,
    dataset_name: str,
    model_name: str,
    run_id: str,
    report_dir: Path | str,
    timeout_seconds: int,
    split: str = "test",
    namespace: str = "swebench",
) -> tuple[Producer[Any, Any], Trigger[SelectedPatch, Any]]:
    def run_harness(model_patch: str) -> HarnessOutcome:
        return run_swebench_one(
            instance_id,
            model_patch,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=run_id,
            report_dir=report_dir,
            timeout_seconds=timeout_seconds,
            split=split,
            namespace=namespace,
        )

    grader: Producer[Any, Any] = Producer(
        grade_producer_factory(instance_id, run_harness),
        (GradeResult,),
        name=_GradeKind.GRADER,
        deterministic=False,
    )
    grade: Trigger[SelectedPatch, Any] = Trigger(
        on=SelectedPatch,
        start=grader,
        input=lambda context: {"model_patch": context.event.model_patch},
        policy=Once(),
        name=_GradeTrig.GRADE,
    )
    return grader, grade
```

2. **`research/tests/swebench/test_grade_producer.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the grade producer that turns a harness outcome into one GradeResult."""

from __future__ import annotations

import pytest

from example_topologies.recorded_events import recorded
from research.swebench.grade_producer import grade_piece, grade_producer_factory
from research.swebench.harness import HarnessOutcome
from research.swebench.solver import records
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Initial, Producer, Topology
from substrate_assays.assay_format import Verdict


@pytest.mark.parametrize(
    ("outcome", "verdict", "reason"),
    [
        (HarnessOutcome(verdict=Verdict.PASS, detail="ok"), "pass", ""),
        (HarnessOutcome(verdict=Verdict.FAIL, detail="ok"), "fail", ""),
        (HarnessOutcome(verdict=Verdict.NO_VERDICT, reason="timed_out"), "no_verdict", "timed_out"),
    ],
)
async def test_an_outcome_is_recorded_with_its_word_and_its_reason(outcome, verdict, reason):
    graded = []

    def run_harness(model_patch):
        graded.append(model_patch)
        return outcome

    grade = grade_producer_factory("test__instance", run_harness)

    results = [result async for result in grade({"model_patch": "any"})]

    assert results == [GradeResult(instance_id="test__instance", verdict=verdict, reason=reason)]
    assert graded == ["any"]


async def test_a_selected_patch_is_graded_once(tmp_path):
    async def select(_given):
        yield SelectedPatch(slot=0, model_patch="", reason="test")
        yield SelectedPatch(slot=1, model_patch="", reason="test")

    selector = Producer(select, (SelectedPatch,), deterministic=True)
    grader, grade = grade_piece(
        instance_id="test__instance",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="test-model",
        run_id="test-run",
        report_dir=tmp_path / "reports",
        timeout_seconds=60,
    )

    await Topology(
        producers=(selector, grader), triggers=(grade,), initial=(Initial(selector, None),)
    ).run(tmp_path / "run")

    assert recorded(tmp_path / "run", GradeResult) == [
        GradeResult(instance_id="test__instance", verdict="fail", reason="")
    ]


def test_grade_result_exported_from_records():
    assert "GradeResult" in records.__all__
```

### Content assertions

- `sh -c '! grep -nE "hasattr|inp\b" research/swebench/grade_producer.py'`
- `sh -c '! grep -n "monkeypatch" research/tests/swebench/test_grade_producer.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/grade_producer.py research/tests/swebench/test_grade_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/grade_producer.py research/tests/swebench/test_grade_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/grade_producer.py research/tests/swebench/test_grade_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

A topology with the piece runs and records one `GradeResult`. The patch is empty, so the harness is not started.

## rules

- 16: the input has a type, and the word of a verdict is the verdict's own value.
- 18, 21: the body is handed the harness, so a test gives it an outcome without replacing a name in a module.

## done criteria

The grader is tested by what it yields and by what it records.

## notes

`grade_producer_factory` took the seven settings of the harness to hand them on. Only `grade_piece` and one test called it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
