---
id: 286
status: pending
phase: 4
pass_kind: functional
---

# Sprint 286 — the Game of Life has its two records

## scope

`examples/game_of_life/ci_configuration.py` is created with two runs, the blinker over two generations and the glider over four. The record script writes `records/ci_mode.record` and `records/glider.record` from them.

## prerequisites

- 014 (the record scripts find the examples by their folders)
- 283 (creates `examples/game_of_life/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/game_of_life/topology.py`, as card 283 creates it
- `src/substrate/examples/ci_configurations.py`, `game_of_life_with_glider`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `GameOfLife`

### Consumes

- the files under `context_files`

### Invariants

- The two configurations are those that have a record today.
- The records under `src/substrate/examples/` do not change.

## artifact contract

### Files created

- `examples/game_of_life/ci_configuration.py`
- `examples/game_of_life/records/ci_mode.record/` and `examples/game_of_life/records/glider.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/game_of_life/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The runs of the Game of Life that have a committed record, and the folder of the records."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.topology.runtime import RunOptions

from .grid import BLINKER, GLIDER
from .topology import GameOfLife

RECORDS = Path(__file__).parent / "records"


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await GameOfLife(BLINKER, generations=2).run(record_root, **options)


async def glider(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await GameOfLife(GLIDER, generations=4).run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "glider": glider}
```

**`examples/game_of_life/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/game_of_life/records/ci_mode.record/manifest.json`
- `test -f examples/game_of_life/records/glider.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"Generation\"" examples/game_of_life/records/ci_mode.record/*.jsonl)" -eq 3'`
- `sh -c 'test "$(grep -hc "\"kind\":\"Generation\"" examples/game_of_life/records/glider.record/*.jsonl)" -eq 5'`
- `sh -c '! grep -hE "ProducerFailed|PredicateQuarantined|InputBuildFailed" examples/game_of_life/records/*/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.game_of_life` returns 0
- `git add examples/game_of_life` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.game_of_life'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/game_of_life/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/game_of_life/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/game_of_life/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- `BLINKER` over two generations and `GLIDER` over four.

### Expected runtime signals

- Three `Generation` in the first record and five in the second.
- No failed Producer, no quarantined Predicate and no input that could not be built.

## rules

- 11: the scripts know `RECORDS` and `RUNS` and nothing else of the example.
- 16: the two patterns are read from `grid.py`.
- 18: the place of the records is named here, at the edge.

## done criteria

Both records are committed, and a fresh run of each matches it event for event.

## notes

C9: the records are new, at a new place, and by design differ from the old ones in three ways: the bodies are plain functions, so their `qualname` in the manifest changes; the Views have the names of `kind_buffer`, `kind_count` and `grid`; and `sidecar/`, which a run leaves empty, is not tracked by git. The grids, the cells and their order are the same.

The glider is there because the blinker is its own mirror image, and a reader that turns a grid round shows the blinker right and the glider wrong.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the records it writes, one concept.
