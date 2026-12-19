---
id: 298
status: pending
phase: 4
pass_kind: functional
---

# Sprint 298 — k-means has its record

## scope

`examples/k_means/ci_configuration.py` is created with nine points in three groups and the run that clusters them. The record script writes `records/ci_mode.record` from it.

## prerequisites

- 014 (the record scripts find the examples by their folders)
- 296 (creates `examples/k_means/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/k_means/topology.py`, as card 296 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `KMeans`

### Consumes

- the files under `context_files`

### Invariants

- The run settles before its rounds are used.

## artifact contract

### Files created

- `examples/k_means/ci_configuration.py`
- `examples/k_means/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/k_means/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run of k-means that has a committed record, and the folder of the record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.topology.runtime import RunOptions

from .topology import KMeans

RECORDS = Path(__file__).parent / "records"

POINTS = (
    (1.0, 1.0),
    (2.0, 1.0),
    (8.0, 8.0),
    (1.0, 2.0),
    (9.0, 8.0),
    (1.0, 8.0),
    (8.0, 9.0),
    (2.0, 9.0),
    (1.0, 9.0),
)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await KMeans(POINTS, cluster_count=3, rounds=10).run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/k_means/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/k_means/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"CentersMoved\"" examples/k_means/records/ci_mode.record/*.jsonl)" -eq 3'`
- `sh -c 'test "$(grep -hc "\"kind\":\"Settled\"" examples/k_means/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c '! grep -hE "ProducerFailed|PredicateQuarantined|InputBuildFailed" examples/k_means/records/*/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.k_means` returns 0
- `git add examples/k_means` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.k_means'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/k_means/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/k_means/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/k_means/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- `POINTS`, nine points in three groups of three.

### Expected runtime signals

- Four `Assigned`, three `CentersMoved` and one `Settled`.
- No failed Producer, no quarantined Predicate and no input that could not be built.

## rules

- 11: the scripts know `RECORDS` and `RUNS` and nothing else of the example.
- 18: the place of the record is named here, at the edge.

## done criteria

The record is committed, and a fresh run matches it event for event.

## notes

C9: the record is new, because the example is new.

Two of the first three points are in one group, so the first centers are badly placed and the record shows them travel: one leaves the group near (1, 1) for the one near (1, 9). The run settles in round 4, with each center in the middle of its three points.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the record it writes, one concept.
