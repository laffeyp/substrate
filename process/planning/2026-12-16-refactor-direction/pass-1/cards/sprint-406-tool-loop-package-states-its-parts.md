# Sprint 406 — `topologies/tool_loop/__init__.py` states the tool loop's parts

```yaml
---
id: 406
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: add (an empty package marker states its surface). Written against substrate `fbddbee4`.

## scope

`src/substrate/topologies/tool_loop/__init__.py` holds the licence header and a docstring that names `substrate.agents.tool_loop`, a path that does not exist. Replace the docstring with one plain sentence, and import and list in `__all__` the package's public parts: the event kinds `FinalAnswer`, `ToolCall`, `ToolCallOrigin`, `ToolProgress`, `ToolResult` from `events.py`; `ModelStep` from `model_step.py`; `tool_loop_topology` from `topology.py`. The property to check: the file has an `import` and an `__all__`, its docstring is one line, and the submodule attributes `model_step` and `tool_runner` of the package are still modules.

## prerequisites

- 401
- 404

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/tool_loop/__init__.py`, all 3 lines
- `src/substrate/topologies/tool_loop/events.py`, `model_step.py`, `topology.py`, their import lines and top-level names

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Every existing import path stays: `substrate.topologies.tool_loop.events`, `.model_step`, `.tool_runner`, `.topology` (substrate-ui imports the first three).
- The functions `model_step` and `tool_runner` are not re-exported: a package attribute of that name would shadow the submodule of the same name, and `import substrate.topologies.tool_loop.tool_runner as t` would then bind the function (Python reference, "The import system", 5.4.2, submodules bound on the parent).

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/__init__.py`

### Steps

1. Replace line 3, `"""substrate.agents.tool_loop: the model -> tool -> model loop and what it writes on the record."""`, with these lines (lines 1–2, the licence header, stay):

```python
"""The tool loop: a model calling tools until it gives a FinalAnswer, and the events it records."""

from .events import FinalAnswer, ToolCall, ToolCallOrigin, ToolProgress, ToolResult
from .model_step import ModelStep
from .topology import tool_loop_topology

__all__ = [
    "FinalAnswer",
    "ModelStep",
    "ToolCall",
    "ToolCallOrigin",
    "ToolProgress",
    "ToolResult",
    "tool_loop_topology",
]
```

   The file ends with a newline after `]`.

### Content assertions

- `sed -n 3p src/substrate/topologies/tool_loop/__init__.py` prints `"""The tool loop: a model calling tools until it gives a FinalAnswer, and the events it records."""`.
- `sh -c "! grep -q 'substrate.agents' src/substrate/topologies/tool_loop/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import types, substrate.topologies.tool_loop as p; assert all(hasattr(p, n) for n in p.__all__) and len(p.__all__) == 7; assert isinstance(p.model_step, types.ModuleType) and isinstance(p.tool_runner, types.ModuleType)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies.tool_loop.tool_runner as t, substrate.topologies.tool_loop.model_step as m; assert callable(t.tool_runner) and callable(m.model_step)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/tool_loop/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/tool_loop/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/tool_loop/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop -q`

## observation contract

- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The package marker states seven public names and one sentence, the submodule paths are unchanged, and every command above returns 0.

## notes

- Inventory instances T-E2 (docstring-only `__init__.py`) and T-D9 (docstring names `substrate.agents.tool_loop`), one card: the card that refills a file writes its description (Settled 5 of `DECK-chunk-1.md`).
- Import order is safe: `events.py` imports nothing of the package; `model_step.py` imports `events`; `topology.py` imports `events`, `model_step` and `tool_runner` by absolute path, all already loaded or loadable while the package is initialising.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 1 file, one concept.
