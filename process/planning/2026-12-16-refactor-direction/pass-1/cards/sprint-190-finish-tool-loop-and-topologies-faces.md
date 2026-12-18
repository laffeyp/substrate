---
id: 190
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 190 — the tool_loop and topologies package faces

## scope

Finish `src/substrate/topologies/tool_loop/__init__.py` and `src/substrate/topologies/__init__.py`: each imports its package's public names, lists them in `__all__`, and opens with one plain sentence.

## prerequisites

- 185, 186, 187, 188, 189 (the topologies the faces import, finished)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/tool_loop/__init__.py`
- `src/substrate/topologies/__init__.py`
- `src/substrate/topologies/tool_loop/events.py`
- `src/substrate/topologies/tool_loop/model_step.py`
- `src/substrate/topologies/tool_loop/tool_runner.py`
- `src/substrate/topologies/tool_loop/topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No module of `models/`, `tools/` or the library imports `substrate.topologies`, so the faces close no cycle.
- `from substrate.topologies.tool_loop.model_step import …` and `from substrate.topologies.tool_loop.tool_runner import …` keep working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/__init__.py`
- `src/substrate/topologies/__init__.py`

### Edits

**`src/substrate/topologies/tool_loop/__init__.py`**, line 3, the last line of the file. Old:

```
"""substrate.agents.tool_loop: the model -> tool -> model loop and what it writes on the record."""
```

New:

```
"""The tool loop: a model calling tools until it gives a FinalAnswer, and the events it records."""

from .events import (
    FINAL_ANSWER,
    INJECTED_EVENT_KINDS,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolCallOrigin,
    ToolProgress,
    ToolResult,
)
from .model_step import (
    ModelStep,
    answer_text,
    model_step,
    step_input,
    stopped_answer,
    trailing_failures,
)
from .tool_runner import build_tool_context, emit_tool_progress, tool_runner
from .topology import tool_loop_topology

__all__ = [
    "FINAL_ANSWER",
    "INJECTED_EVENT_KINDS",
    "TOOL_CALL",
    "TOOL_RESULT",
    "FinalAnswer",
    "ModelStep",
    "ToolCall",
    "ToolCallOrigin",
    "ToolProgress",
    "ToolResult",
    "answer_text",
    "build_tool_context",
    "emit_tool_progress",
    "model_step",
    "step_input",
    "stopped_answer",
    "tool_loop_topology",
    "tool_runner",
    "trailing_failures",
]
```

**`src/substrate/topologies/__init__.py`**, whole file, lines 1–2. Old:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The reusable topologies: best-of-N, code review, coding flow and the tool loop."""

from .best_of_n import best_of_n_fragment
from .code_review import code_review_topology
from .coding_flow import coding_flow_topology
from .tool_loop import tool_loop_topology

__all__ = [
    "best_of_n_fragment",
    "code_review_topology",
    "coding_flow_topology",
    "tool_loop_topology",
]
```

### Content assertions

- `sh -c '! grep -q "substrate.agents" src/substrate/topologies/tool_loop/__init__.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies as t, substrate.topologies.tool_loop as l; assert all(hasattr(p, n) for p in (t, l) for n in p.__all__)"`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.topologies.tool_loop.model_step import ModelStep, model_step; from substrate.topologies.tool_loop.tool_runner import tool_runner; from substrate.topologies.code_review.ci_configuration import RECORD"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/tool_loop/__init__.py src/substrate/topologies/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/tool_loop/__init__.py src/substrate/topologies/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/tool_loop/__init__.py src/substrate/topologies/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/tool_loop/__init__.py src/substrate/topologies/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/tool_loop/__init__.py or topologies/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop tests/agents/patterns` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Both packages import and list their public names, and the checks above exit 0.

## notes

`model_step` and `tool_runner` each name both a module and the function it defines. On the package the name is now the function. `from …model_step import name` reads the module from `sys.modules` and is unaffected; only `import substrate.topologies.tool_loop.model_step as x` or a dotted patch string would meet the function. A `git grep` over both repositories finds neither form. `topologies/` holds no module of its own, so its face states the four topologies its packages hold. `events.py` and `model_step.py` already meet the form and get no card.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
