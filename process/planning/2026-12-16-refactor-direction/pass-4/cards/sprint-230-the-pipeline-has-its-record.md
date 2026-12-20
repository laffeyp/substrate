---
id: 230
status: pending
phase: 4
pass_kind: functional
---

# Sprint 230 — the pipeline has its CI configuration and its record

## scope

`examples/pipeline/ci_configuration.py` is created with the stand-in Responder and the run `ci_mode`, which runs four rows to the pause and resumes with the operator's override. The record script writes `records/ci_mode.record` from it. This record takes the place of `docs/walkthroughs/records/r2`.

## prerequisites

- 014 (the record scripts write a run that pauses and is resumed)
- 229 (creates `Pipeline`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/pipeline/topology.py`, as card 229 creates it
- `scripts/gen_walkthrough_records.py`, `_gen_r2`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Pipeline`

### Consumes

- the files under `context_files`

### Invariants

- The rows, the seed and the three faulty rows are those of `_gen_r2`.
- `docs/walkthroughs/records/` does not change.

## artifact contract

### Files created

- `examples/pipeline/ci_configuration.py`
- `examples/pipeline/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/pipeline/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The pipeline with a stand-in Responder and three faulty rows, and the folder of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import Initial, RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import OPERATOR, Faults, OperatorOverride, Pipeline

RECORDS = Path(__file__).parent / "records"
ROWS = ("alpha", "beta", "gamma", "delta")
FAULTS = Faults(once=1, always=2, malformed=3)
OVERRIDE = OperatorOverride(row=2, note="operator approved manual recovery")


def stand_in_transformer() -> Responder:
    return DeterministicResponder(seed=0)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    pipeline = Pipeline(ROWS, transformer=stand_in_transformer(), faults=FAULTS, deterministic=True)
    await pipeline.run(record_root, persistent=True, **options)
    return await pipeline.resume(record_root, Initial(OPERATOR, OVERRIDE), **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/pipeline/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/pipeline/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"Transformed\"" examples/pipeline/records/ci_mode.record/*.jsonl)" -eq 2'`
- `sh -c 'test "$(grep -hc "\"kind\":\"Recovered\"" examples/pipeline/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c 'test "$(grep -hc "\"kind\":\"substrate.InputBuildFailed\"" examples/pipeline/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c '! grep -hE "\"kind\":\"substrate.(ProducerFailed|PredicateQuarantined)\"" examples/pipeline/records/ci_mode.record/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.pipeline` returns 0
- `git add examples/pipeline` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.pipeline'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/pipeline/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/pipeline/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/pipeline/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- Four rows: row 0 is sound, row 1 is refused once, row 2 is refused always, row 3 is malformed.

### Expected runtime signals

- Two `Transformed`, for the rows 0 and 1; one `RetryExhausted`; one `substrate.InputBuildFailed`; after the pause one `OperatorOverride` and one `Recovered`, in one record.

## rules

- 11: the scripts know `RECORDS` and `RUNS`; that this run has two halves is the example's.
- 16: the rows, the faults and the override are here once; the command line and the tests read them from here.

## done criteria

The record is committed, and a fresh run matches it event for event.

## notes

C9: the record is new by design. Against `r2` the retry of row 1 asks for "beta" and not for the junk, the pause comes after the last row is done, the operator's event is started by `input-operator-override`, the inputs are Structs, each answer is preceded by its `ModelUsage`, and the refused payload of row 2 is `<<invalid>>`, as that of row 1 is, where `r2` had `<<persistently-invalid>>`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the record it writes, one concept.
