---
id: 190
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 190 — code evolution runs without a model

## scope

`examples/code_evolution/ci_configuration.py` is created. It holds the task, the stand-in that answers it with a program that passes, the place of the records and the run `ci_mode`: one candidate at a time for two generations.

## prerequisites

- 188, 189 (the class and its template)
- 008 (creates `examples/prompts.py`)
- 014 (the record scripts read `RECORDS` and `RUNS`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "Reproducible records"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers"
- `examples/code_evolution/topology.py`, as card 188 creates it
- `src/substrate/topologies/coding_flow/task.py`

## signal contract

### Emits

- `Spawn`, `ModelUsage`, `Genome`, `Fitness`, `Evolved`, when `ci_mode` is run

### Consumes

- the files under `context_files`

### Invariants

- The task is the old default, the key-value store.

## artifact contract

### Files created

- `examples/code_evolution/ci_configuration.py`

### Files modified

- none

### Edits

**`examples/code_evolution/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code evolution with a stand-in for its model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topologies.coding_flow.task import kvstore_task
from substrate.topology.runtime import RunOptions

from .selection import Selection
from .topology import CodeEvolution

RECORDS = Path(__file__).parent / "records"

TASK = kvstore_task()
MUTATOR = DeterministicResponder(menu=[TASK.ci_good])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    evolution = CodeEvolution(
        TASK,
        responders=[MUTATOR],
        prompts=prompt_environment("examples.code_evolution"),
        selection=Selection(max_generations=2),
        candidates=1,
        deterministic=True,
    )
    return await evolution.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

### Content assertions

- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -c "import asyncio, sys; from pathlib import Path; from examples.code_evolution.ci_configuration import ci_mode; assert asyncio.run(ci_mode(Path(sys.argv[1]))).status.value == \"finalised\"" "$d" && grep -q "\"kind\":\"Evolved\"" "$d"/events-*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_evolution/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_evolution/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_evolution/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_evolution` returns 0

## observation contract

Card 191 writes and compares the record.

## rules

- 12: the task and the program that passes its gate are those of `coding_flow`.
- 18: the choice of the Responder and the reading of the template are here, at the edge.

## done criteria

`ci_mode` runs two generations to an `Evolved` with no model.

## notes

With one candidate there is one Producer at a time, so the events come in one order. The gate runs `ruff`, `mypy` and `pytest`, which `dev` installs; without them every program fails its gate and the search ends in `Exhausted`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] One file, one concept.
