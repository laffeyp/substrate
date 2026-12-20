---
id: 197
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 197 — the calculator's tool loop is a named Topology

## scope

The package `examples/tool_loop/` is created with `topology.py`, whose class `ToolLoop` includes the library's tool loop with the calculator's two tools and the model it is handed.

## prerequisites

- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/tool_loop/calculator.py`, the old form
- `src/substrate/topologies/tool_loop/topology.py` and `model_step.py`
- `src/substrate/tools/calculator.py`
- `src/substrate/topology/topology.py`, `includes`

## signal contract

### Emits

- `ToolCall`, `ToolResult`, `FinalAnswer`, the library's events, when the class is run

### Consumes

- the files under `context_files`

### Invariants

- The old module is unchanged and works.

## artifact contract

### Files created

- `examples/tool_loop/__init__.py`
- `examples/tool_loop/topology.py`

### Files modified

- none

### Edits

**`examples/tool_loop/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop: a model works out a sum with the two tools of a calculator."""

from .topology import ToolLoop

__all__ = ["ToolLoop"]
```

**`examples/tool_loop/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A model calls the calculator's tools, reads each result, and answers when it is done."""

from __future__ import annotations

from substrate import Topology
from substrate.models.model_call import Responder
from substrate.tools.calculator import CALCULATOR
from substrate.topologies.tool_loop import tool_loop_topology
from substrate.topologies.tool_loop.model_step import model_step


class ToolLoop(Topology):
    def __init__(
        self, task: str, *, model: Responder, max_steps: int = 4, deterministic: bool = False
    ) -> None:
        if max_steps < 1:
            raise ValueError(f"max_steps must be >= 1, got {max_steps}")
        loop = tool_loop_topology(
            model_step=model_step(model, CALCULATOR, task),
            tools=CALCULATOR,
            max_steps=max_steps,
            deterministic=deterministic,
        )
        super().__init__(includes=(loop,), initial=loop.initial, termination=loop.termination)
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.tool_loop import ToolLoop"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/tool_loop` returns 0

## observation contract

Cards 198, 199, 201 and 202 observe the class.

## rules

- 12: the loop, its model step and the tools are the library's.
- 14: the caller hands over the model; a scripted step and a live one are no longer two functions.
- 19: fewer than one step is refused before anything runs, because the loop lets the model call a tool before it looks at the limit.

## done criteria

The class is the library's loop, given a model, the calculator and a task.

## notes

`includes=` takes over the Producers, Views, Triggers and Routes of the loop, not its `initial` or its `termination`, so both are handed on (`CHUNKS.md`).

The old scripted `model_step` stood in for the library's own. Here a stand-in is a Responder, as in every other example, so the library's model step runs in both cases. The example has no `templates/`: its prompts are the library's model step's, and its own text is the task.

The events belong to `substrate.topologies.tool_loop`, so the face names the class alone.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the library's events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] Later cards hold the observation.
- [x] Two files, one concept.
