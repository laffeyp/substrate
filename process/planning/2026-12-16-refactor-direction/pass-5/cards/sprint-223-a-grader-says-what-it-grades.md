---
id: 223
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 223 — a grader says what it grades

## scope

An oracle takes the ground truth as an `object`, and the coding grader checks that it was given a `CodingProblem`. `coding.py` reads the chosen candidate by the types of its events, and builds its four arms with one function.

## prerequisites

- 013 (moves `Verdict`), 113, 162, 163, 166, 168 (the imports of `coding.py`)
- 182 (gives `test_assay_oracle.py`, which this card runs, a loop of its own)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/assay/oracle.py`
- `research/assay/coding.py`, as card 166 leaves it
- `research/assay/suite.py`
- `example_topologies/best_of_n/events.py`, `example_topologies/coding_flow/__init__.py`
- `research/tests/assay/test_assay_coding.py`, and `test_assay_oracle.py` as card 182 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `coding_suite` and `coding_oracle` take what they take today, and the suite has the same name, version, arms, roles, control and texts.
- Each arm runs the flow with the same number of drafts and rounds: 1 and 1, 1 and 1, one draft for each weak model and 1, one draft for each weak model and `max_rounds`.
- A grade has the same verdict and the same detail.
- `LogProjectionOracle` and `ExternalGraderOracle` take what they take today; the oracles of `research/swebench/` still are `Oracle`s.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/oracle.py`
- `research/assay/coding.py`

### Edits

1. **`research/assay/oracle.py`**. Old:

```python
from collections.abc import Callable, Iterable, Mapping
from typing import Any, Protocol, runtime_checkable
```

New:

```python
import operator
from collections.abc import Callable, Iterable, Mapping
from typing import Any, Protocol, runtime_checkable
```

Old:

```python
class Oracle(Protocol):
    def grade(self, record: Record, ground_truth: Any) -> Result: ...
```

New:

```python
class Oracle(Protocol):
    def grade(self, record: Record, ground_truth: object) -> Result: ...
```

Old:

```python
        self._extract = extract
        self._metric = metric
        self._compare: Callable[[Any, Any], bool] = compare or (
            lambda observed, target: bool(observed == target)
        )

    def grade(self, record: Record, ground_truth: Any) -> Result:
```

New:

```python
        self._extract = extract
        self._metric = metric
        self._compare: Callable[[Any, Any], bool] = compare or operator.eq

    def grade(self, record: Record, ground_truth: object) -> Result:
```

Old, in `ExternalGraderOracle`:

```python
    def grade(self, record: Record, ground_truth: Any) -> Result:
        envelopes = list(record)
        passed, detail = self._grader(envelopes, ground_truth)
```

New:

```python
    def grade(self, record: Record, ground_truth: object) -> Result:
        envelopes = list(record)
        passed, detail = self._grader(envelopes, ground_truth)
```

2. **`research/assay/coding.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The firewalled coding Suite: dev tests for the loop, held-out tests for the oracle."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence

from msgspec import Struct, convert

from example_topologies.best_of_n import Candidate, Solved
from example_topologies.coding_flow import (
    CodingFlow,
    CodingTask,
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
    walkthrough_responders,
)
from research.assay.oracle import Envelope, ExternalGraderOracle
from research.assay.suite import ABLATION, BASELINE, FULL, Arm, Case, Suite
from substrate import Topology
from substrate_command_line.interpreter import own_interpreter_env

_PASSED_RE = re.compile(r"(\d+)\s+passed")


class CodingProblem(Struct, frozen=True):
    problem_id: str
    spec: str
    dev_gate: str
    dev_fixtures: dict[str, str]
    grading_command: str
    grading_tests: dict[str, str]


def coding_oracle(*, timeout: float = 120.0) -> ExternalGraderOracle:
    def grader(record: list[Envelope], ground_truth: object) -> tuple[bool, str]:
        if not isinstance(ground_truth, CodingProblem):
            raise TypeError(
                f"the coding oracle grades a CodingProblem, got {type(ground_truth).__name__}"
            )
        response = _chosen_response(record)
        if response is None:
            return (False, "no candidate passed the dev gate (Exhausted) — no solution to grade")
        return _grade_held_out(ground_truth, response, timeout=timeout)

    return ExternalGraderOracle(grader=grader, metric="resolved")


def _chosen_response(record: Sequence[Envelope]) -> str | None:
    chosen = next(_events(record, Solved), None)
    if chosen is None:
        return None
    for candidate in _events(record, Candidate):
        if (candidate.round, candidate.slot) == (chosen.round, chosen.slot):
            return candidate.response
    return None


def _events[E: Struct](record: Sequence[Envelope], event_type: type[E]) -> Iterator[E]:
    for envelope in record:
        if envelope["kind"] == event_type.__name__:
            yield convert(envelope["payload"], event_type)


def _grade_held_out(
    problem: CodingProblem, response: str, *, timeout: float
) -> tuple[bool, str]:
    drafted = sanitize_candidate_artifacts(parse_artifacts(response))
    result = run_gate(
        {**drafted, **problem.grading_tests},
        problem.grading_command,
        timeout=timeout,
        environment=own_interpreter_env(),
    )
    expected = sum(test.count("def test_") for test in problem.grading_tests.values())
    is_resolved = result.passed and _did_held_out_pass(result.summary, expected)
    return (
        is_resolved,
        f"held-out grade: {'resolved' if is_resolved else 'not resolved'} "
        f"(rc={result.returncode}; need >= {expected} held-out tests reported passed)",
    )


def _did_held_out_pass(summary: str, expected: int) -> bool:
    lowered = summary.lower()
    if expected <= 0 or " failed" in lowered or " error" in lowered:
        return False
    reported = _PASSED_RE.search(summary)
    return reported is not None and int(reported.group(1)) >= expected


def coding_suite(
    problems: Sequence[CodingProblem],
    *,
    strong_model: str,
    weak_models: Sequence[str],
    equivalence_margin: float = 0.1,
    pass_k: int = 1,
    max_rounds: int = 2,
) -> Suite:
    if not weak_models:
        raise ValueError("coding_suite needs at least one weak model")
    weak = list(weak_models)
    return Suite(
        name="coding-firewalled",
        version="0.1",
        cases=tuple(
            Case(case_id=problem.problem_id, payload={}, ground_truth=problem)
            for problem in problems
        ),
        arms=(
            _flow_arm("strong_ref", BASELINE, [strong_model], max_rounds=1),
            _flow_arm("weak_single", ABLATION, weak[:1], max_rounds=1),
            _flow_arm("ensemble_no_correction", ABLATION, weak, max_rounds=1),
            _flow_arm("full", FULL, weak, max_rounds=max_rounds),
        ),
        oracle=coding_oracle(),
        control_arm="strong_ref",
        primary_metric="resolved-held-out",
        null_rule=(
            "the headline is the TOST verdict on `full` vs the strong control: `equivalent` (CI inside "
            "±margin) means free orchestration reached the strong model; `inferior` means a real gap "
            "remains; non-significance alone is never read as either."
        ),
        equivalence_margin=equivalence_margin,
        pass_k=pass_k,
    )


def _flow_arm(name: str, role: str, models: list[str], *, max_rounds: int) -> Arm:
    def build(case: Case) -> Topology:
        return CodingFlow(
            _task(case.ground_truth),
            responders=walkthrough_responders(models),
            n=len(models),
            max_rounds=max_rounds,
            environment=own_interpreter_env(),
        )

    return Arm(name, build, role=role)


def _task(problem: CodingProblem) -> CodingTask:
    return CodingTask(
        name=problem.problem_id,
        spec=problem.spec,
        gate=problem.dev_gate,
        fixtures=problem.dev_fixtures,
        ci_good="",
        ci_bad="",
    )
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/assay/oracle.py research/assay/coding.py
```

### Content assertions

- The suite has the arms it had, and an oracle refuses what is no problem:

```
uv run --locked --extra dev --python 3.12 python -c '
from research.assay.coding import coding_oracle, coding_suite
from research.assay.coding_problems import coding_problem_bank
suite = coding_suite(coding_problem_bank(), strong_model="s", weak_models=["w1", "w2"])
assert [(arm.name, arm.role) for arm in suite.arms] == [
    ("strong_ref", "baseline"), ("weak_single", "ablation"),
    ("ensemble_no_correction", "ablation"), ("full", "full")]
for arm in suite.arms:
    arm.build(suite.cases[0])
try:
    coding_oracle().grade([], "a string")
except TypeError as error:
    assert "got str" in str(error)
else:
    raise SystemExit(1)
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay/oracle.py research/assay/coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_coding.py research/tests/assay/test_coding_problems.py research/tests/assay/test_assay_cells.py research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_suite.py tests/test_structure.py` returns 0

## observation contract

`test_coding_problems.py` grades a reference solution of every problem of the bank with the real gate, and `test_assay_coding.py` grades candidates that try to get past the held-out tests.

## rules

- 12: `operator.eq` compares, and `convert` reads an event, as `example_topologies/` does.
- 14: what the grader does is three steps: find the chosen candidate, grade it, read the summary.
- 16: the events are read as `Solved` and `Candidate`, and the ground truth is checked where it enters.
- 19: a ground truth of the wrong type is refused by name; before, the first missing attribute said it.

## done criteria

No parameter of the two modules is `Any`.

## notes

Each arm gives one draft to each of its models, so the number of drafts is worked out from the list, where it was passed beside it.

A grader still takes its ground truth as `Any` in the type `ExternalGraderOracle` asks for, because each grader names its own, and a `Callable` that took `object` would refuse a grader that takes a `str`.

A record whose `Candidate` is kept as a blob was refused with a `KeyError` and is now refused with a `ValidationError`; the caller reads either as the failure of the cell.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
