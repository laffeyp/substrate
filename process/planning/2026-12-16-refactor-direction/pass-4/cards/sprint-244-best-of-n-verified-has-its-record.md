---
id: 244
status: pending
phase: 4
pass_kind: functional
---

# Sprint 244 — best-of-N verified has its CI configuration and its record

## scope

`examples/best_of_n_verified/ci_configuration.py` is created with a stand-in drafter, a check and the run `ci_mode`. The record script writes `records/ci_mode.record` from it.

## prerequisites

- 014 (the record scripts find the examples by their folders)
- 243 (creates `BestOfNVerified`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/best_of_n_verified/topology.py` and `examples/best_of_n_verified/verification.py`, as cards 243 and 242 create them
- `../substrate-ui/tests/orchestration/applications/application_ci_topologies.py`, `best_of_n_verified_ci`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `BestOfNVerified`

### Consumes

- the files under `context_files`

### Invariants

- The task, the seed, the check and the numbers are those of `best_of_n_verified_ci`.
- The record in substrate-ui does not change.

## artifact contract

### Files created

- `examples/best_of_n_verified/ci_configuration.py`
- `examples/best_of_n_verified/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/best_of_n_verified/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Best-of-N verified with a stand-in drafter and a check, and the folder of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import BestOfNVerified
from .verification import verify_by_check

RECORDS = Path(__file__).parent / "records"
TASK = "double 3 to produce 6"


def stand_in_drafter() -> Responder:
    return DeterministicResponder(seed=11)


def has_answer_six(response: str) -> tuple[bool, str]:
    if "6" in response:
        return True, "found 6"
    return False, "did not find 6"


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    best = BestOfNVerified(
        TASK,
        drafter=stand_in_drafter(),
        verify=verify_by_check(has_answer_six),
        prompts=prompt_environment("examples.best_of_n_verified"),
        n=2,
        max_rounds=1,
        deterministic=True,
    )
    return await best.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/best_of_n_verified/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/best_of_n_verified/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"Verdict\"" examples/best_of_n_verified/records/ci_mode.record/*.jsonl)" -eq 2'`
- `sh -c 'test "$(grep -hcE "\"kind\":\"(Solved|Exhausted)\"" examples/best_of_n_verified/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c '! grep -hE "\"kind\":\"substrate.(ProducerFailed|PredicateQuarantined|InputBuildFailed)\"" examples/best_of_n_verified/records/ci_mode.record/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.best_of_n_verified` returns 0
- `git add examples/best_of_n_verified` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.best_of_n_verified'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/best_of_n_verified/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/best_of_n_verified/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/best_of_n_verified/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- A drafter with the seed 11, asked twice in one round, and a check that looks for a six.

### Expected runtime signals

- Two `Candidate`, two `Verdict`, and one `Solved` or `Exhausted`.

## rules

- 11: the scripts know `RECORDS` and `RUNS` of the example.
- 16: the task, the drafter and the check are here once; the command line reads them from here.

## done criteria

The record is committed, and a fresh run matches it event for event.

## notes

C9: the example had no record in this repository; its old module has one in substrate-ui, which stays with it until pass 5. The new one differs from that in the names of the bodies.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the record it writes, one concept.
