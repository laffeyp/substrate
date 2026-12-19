---
id: 198
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 198 — the calculator's tool loop runs without a model

## scope

`examples/tool_loop/ci_configuration.py` is created. It holds the task, the stand-in that works it out in three replies, the place of the records and the run `ci_mode`.

## prerequisites

- 197 (creates the class)
- 014 (the record scripts read `RECORDS` and `RUNS`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers"
- `examples/tool_loop/topology.py`, as card 197 creates it
- `src/substrate/models/ensemble_responder.py`
- `src/substrate/tools/tool_arguments.py`, `parse_tool_call`

## signal contract

### Emits

- `ToolCall`, `ToolResult`, `FinalAnswer`, when `ci_mode` is run

### Consumes

- the files under `context_files`

### Invariants

- The tool calls are those of the old record: `add(2, 3)`, then `mul(5, 4)`, then the answer 20.

## artifact contract

### Files created

- `examples/tool_loop/ci_configuration.py`

### Files modified

- none

### Edits

**`examples/tool_loop/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The calculator's tool loop with a stand-in for its model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.ensemble_responder import EnsembleResponder
from substrate.models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import ToolLoop

RECORDS = Path(__file__).parent / "records"

TASK = "Use the tools to work out (2 + 3) * 4."
_REPLIES = (
    '{"name": "add", "arguments": {"a": 2, "b": 3}}',
    '{"name": "mul", "arguments": {"a": 5, "b": 4}}',
    "20",
)


def scripted_model() -> Responder:
    return EnsembleResponder([DeterministicResponder(menu=[reply]) for reply in _REPLIES])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    loop = ToolLoop(TASK, model=scripted_model(), deterministic=True)
    return await loop.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

### Content assertions

- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -c "import asyncio, sys; from pathlib import Path; from examples.tool_loop.ci_configuration import ci_mode; assert asyncio.run(ci_mode(Path(sys.argv[1]))).status.value == \"finalised\"" "$d"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/tool_loop/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/tool_loop/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/tool_loop/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/tool_loop` returns 0

## observation contract

Card 199 writes and compares the record.

## rules

- 12: `EnsembleResponder` gives each call to the next of its Responders, and a `DeterministicResponder` with one reply gives that reply. No new stand-in is written.
- 18: the choice of the Responder is here, at the edge.

## done criteria

`ci_mode` runs the loop to its answer with no model.

## notes

`scripted_model` is a function because an `EnsembleResponder` counts its calls, so each run needs a new one.

A probe of these three replies on the library's loop, at `14874fa1`, gave the five events of the old record with the same arguments and outputs.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the library's events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] One file, one concept.
