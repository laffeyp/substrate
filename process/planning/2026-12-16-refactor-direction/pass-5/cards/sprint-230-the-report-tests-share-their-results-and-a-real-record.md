---
id: 230
status: pending
phase: 5
pass_kind: functional
---

# Sprint 230 — the report tests share their results and a real record

## scope

`case_results.py` gives one function for a case's result, `case_result`, one for a suite that is only reported, `reported_suite`, and one that leaves a finished record, `finished_run`. They stand beside the old three until cards 231 to 234 have moved the tests.

## prerequisites

- 013 (changes the module's import), 1148 (`CaseResult`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/case_results.py`, as card 013 leaves it
- `research/assay/control_check.py`, as card 226 leaves it
- `tests/topology/test_run.py`, how a test runs a Topology

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `cr`, `cr_verdict` and `floor_suite` stay, with what they give.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/case_results.py`

### Edits

1. **`research/tests/assay/case_results.py`**. Old:

```python
"""Builds case results and a bare suite for the assay report tests."""

from __future__ import annotations

from research.assay.oracle import EXTERNAL_GRADER, Result
from substrate_assays.assay_format import Verdict
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import FULL, Arm, Case, Suite
```

New:

```python
"""Builds case results, a suite and a finished record for the tests of the assay report."""

from __future__ import annotations

from pathlib import Path

from msgspec import Struct

from research.assay.oracle import EXTERNAL_GRADER, LogProjectionOracle, Result
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import FULL, Arm, Case, Suite
from substrate import Initial, Producer, Topology, quiescence
from substrate_assays.assay_format import Verdict

NO_USAGE = UsageTotals(
    prompt_tokens=0, completion_tokens=0, inference_ms=0, model_calls=0, estimated=False
)


class _Rested(Struct, frozen=True):
    pass


async def _rest(_given):
    yield _Rested()


async def finished_run(root: Path) -> str:
    resting = Producer(_rest, (_Rested,))
    topology = Topology(
        producers=(resting,), initial=(Initial(resting, None),), termination=quiescence()
    )
    await topology.run(root)
    return str(root)


def case_result(
    verdict: Verdict,
    *,
    arm: str = "solver",
    case_id: str = "c0",
    trial: int = 0,
    reproduction: str = "",
    usage: UsageTotals = NO_USAGE,
    recall_at_k: float | None = None,
    full_recall_at_k: bool | None = None,
    root: str = "",
) -> CaseResult:
    return CaseResult(
        arm=arm,
        role=FULL,
        case_id=case_id,
        trial=trial,
        result=Result(
            verdict=verdict,
            score=1.0 if verdict is Verdict.PASS else 0.0,
            metric="resolved",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
            recall_at_k=recall_at_k,
            full_recall_at_k=full_recall_at_k,
        ),
        usage=usage,
        elapsed_ms=0,
        root=root,
        reproduction=reproduction,
    )


def _not_run(_case: Case) -> Topology:
    raise NotImplementedError("the arms of a reported suite are not run")


def reported_suite(*arms: str, control: str, n_cases: int = 1) -> Suite:
    return Suite(
        name="s",
        version="0.1",
        cases=tuple(Case(case_id=f"c{i}", payload={}, ground_truth=None) for i in range(n_cases)),
        arms=tuple(Arm(name=name, build=_not_run) for name in arms),
        oracle=LogProjectionOracle(extract=len),
        control_arm=control,
        primary_metric="resolved",
        null_rule="",
    )
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/case_results.py
```

### Content assertions

- A finished run is a record the control check reads as one:

```
uv run --locked --extra dev --python 3.12 python -c '
import asyncio, tempfile
from pathlib import Path
from research.assay.control_check import PASS, check_control_ran
from research.tests.assay.case_results import case_result, finished_run, reported_suite
from substrate_assays.assay_format import Verdict
root = asyncio.run(finished_run(Path(tempfile.mkdtemp()) / "run"))
result = case_result(Verdict.PASS, arm="control", root=root)
assert check_control_ran([result], reported_suite("control", control="control")).state == PASS
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_report_unpublishable.py` returns 0

## observation contract

The content assertion runs a Topology into a folder and reads its record back.

## rules

- 12: `cr` and `cr_verdict` build the same object, and two tests build it again by hand with a usage or a recall; one function takes all of these.
- 21: a test that needs a control that ran gives it a record of a run, where two tests replaced a private function of `control_check.py`.

## done criteria

One function builds every result the report tests need.

## notes

A suite that is only reported has arms that refuse to run, and an oracle of the project that nobody asks. The old `floor_suite` made both out of `lambda` and `type("O", …)`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
