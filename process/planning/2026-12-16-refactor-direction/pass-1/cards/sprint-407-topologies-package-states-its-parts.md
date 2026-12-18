# Sprint 407 — `topologies/__init__.py` states the four reusable topologies

```yaml
---
id: 407
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: add (an empty package marker states its surface). Written against substrate `fbddbee4`.

## scope

`src/substrate/topologies/__init__.py` holds only the two-line licence header. Give it a one-sentence docstring, import the four topology entry points (`best_of_n_fragment`, `code_review_topology`, `coding_flow_topology`, `tool_loop_topology`) from their subpackages, and list them in `__all__`. The property to check: the file has a one-line docstring, an `import` and an `__all__` of four names, each bound to the subpackage's own object.

## prerequisites

- 405
- 406

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/__init__.py`, both lines
- the `__all__` of `src/substrate/topologies/best_of_n/__init__.py`, `code_review/__init__.py`, `coding_flow/__init__.py`, `tool_loop/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Every existing import path under `substrate.topologies` stays. No name bound here collides with a subpackage name (`best_of_n`, `code_review`, `coding_flow`, `tool_loop`).
- No module under `substrate.topologies` imports `substrate.topologies` itself at module level, and no core module, adapter or test-support module imports `substrate.topologies` (import-linter contracts in `pyproject.toml`), so the new imports add no cycle.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/__init__.py`

### Steps

1. After line 2, `# Copyright (C) 2026 Peter Laffey`, add these lines; the file ends with a newline after `]`:

```python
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

- `sed -n 3p src/substrate/topologies/__init__.py` prints `"""The reusable topologies: best-of-N, code review, coding flow and the tool loop."""`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies as t, substrate.topologies.best_of_n as b, substrate.topologies.code_review as r, substrate.topologies.coding_flow as c, substrate.topologies.tool_loop.topology as l; assert t.__all__ == ['best_of_n_fragment', 'code_review_topology', 'coding_flow_topology', 'tool_loop_topology']; assert t.best_of_n_fragment is b.best_of_n_fragment and t.code_review_topology is r.code_review_topology and t.coding_flow_topology is c.coding_flow_topology and t.tool_loop_topology is l.tool_loop_topology"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.topologies.tool_loop.events import ToolCall; from substrate.topologies.code_review.ci_configuration import RECORD; assert ToolCall and RECORD"` returns 0 (the paths substrate-ui and the tests import first, each in a fresh interpreter).

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_code_review.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_progress.py -q`

## observation contract

- No record changes by design. The full suite, `lint-imports` and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`substrate.topologies` states its four topologies in one sentence and an `__all__`, every subpackage path still imports, and every command above returns 0.

## notes

- Inventory instance T-E1 (`DECK-chunk-2-topologies.md`).
- Filled, not removed: unlike the test and research markers of Settled 15 (`DECK-chunk-1.md`), this folder has a public surface, and `pyproject.toml` names `substrate.topologies` in four import-linter contracts. See the deck's settlement T-S2.
- Eager imports, not the module `__getattr__` of Settled 7: there is no cycle to break here (invariants above), and the subpackages import only standard-library modules and substrate modules the package root already loads.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 1 file, one concept.
