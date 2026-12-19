---
id: 249
status: pending
phase: 4
pass_kind: functional
---

# Sprint 249 — the fan-out review has its CI configuration and its record

## scope

`examples/fanout_review/ci_configuration.py` is created with stand-in reviewers and judge, a fixed change and the run `ci_mode`. The record script writes `records/ci_mode.record` from it.

## prerequisites

- 014 (the record scripts find the examples by their folders)
- 248 (creates `FanoutReview`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/fanout_review/topology.py`, as card 248 creates it
- `src/substrate/topologies/code_review/ci_configuration.py`
- `../substrate-ui/tests/orchestration/applications/application_ci_topologies.py`, `fanout_review_ci`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `FanoutReview`

### Consumes

- the files under `context_files`

### Invariants

- The seeds and the quorum are those of `fanout_review_ci`, and the change is the one it makes.
- The run needs no git repository.

## artifact contract

### Files created

- `examples/fanout_review/ci_configuration.py`
- `examples/fanout_review/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/fanout_review/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The fan-out review with stand-in Responders and a fixed change, and its record's folder."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.topologies.code_review import DEFAULT_ROLES
from substrate.topology.runtime import RunOptions

from .topology import FanoutReview, ReviewSubject

RECORDS = Path(__file__).parent / "records"
SUBJECT = ReviewSubject(
    ref="HEAD~1",
    content=(
        "diff --git a/app.py b/app.py\n"
        "--- a/app.py\n"
        "+++ b/app.py\n"
        "@@ -1,2 +1,2 @@\n"
        " def f(x):\n"
        "-    return x\n"
        "+    return x / 0"
    ),
)


def stand_in_reviewers() -> dict[str, Responder]:
    return {role: DeterministicResponder(seed=seed) for seed, role in enumerate(DEFAULT_ROLES)}


def stand_in_judge() -> Responder:
    return DeterministicResponder(seed=99)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    review = FanoutReview(
        SUBJECT, reviewers=stand_in_reviewers(), judge=stand_in_judge(), deterministic=True
    )
    return await review.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/fanout_review/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/fanout_review/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"ReviewSubject\"" examples/fanout_review/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c 'test "$(grep -hc "\"kind\":\"VerdictRendered\"" examples/fanout_review/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c '! grep -hE "\"kind\":\"substrate.(ProducerFailed|PredicateQuarantined|InputBuildFailed)\"" examples/fanout_review/records/ci_mode.record/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.fanout_review` returns 0
- `git add examples/fanout_review` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.fanout_review'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/fanout_review/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/fanout_review/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/fanout_review/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- A change of one line that divides by zero, five reviewers with the seeds 0 to 4 and a judge with the seed 99.

### Expected runtime signals

- One `ReviewSubject`, then the critiques and one `VerdictRendered`.

## rules

- 11: the scripts know `RECORDS` and `RUNS` of the example.
- 16: the subject and the stand-ins are here once; the tests and the command line read them from here.
- 18: a fixed text stands for the repository, so the record depends on no git.

## done criteria

The record is committed, and a fresh run matches it event for event.

## notes

C9: the example had no record in this repository; its old module has one in substrate-ui, which stays with it until pass 5. `fanout_review_ci` there commits the same change to a repository it makes and reads the diff back; here the diff is written down, without the line of git's object ids.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the record it writes, one concept.
