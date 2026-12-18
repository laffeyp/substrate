# Sprint 363 — `record/projections/__init__.py` states the projections

```yaml
---
id: 363
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (package statement). Written against substrate `fbddbee4` as cards 339–362 leave it.

## scope

Replace the docstring-only `src/substrate/record/projections/__init__.py` with a file that opens with one plain sentence, imports the 16 names the package root publishes from the five projection modules, and lists them in `__all__`. The property to check: the file has an `import` and an `__all__`, and each name in its `__all__` is the object `substrate` publishes under that name.

## prerequisites

- 345, 362

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/projections/__init__.py` (5 lines)
- `src/substrate/__init__.py` lines 81–96 (the names the root takes from `projections`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/record/projections/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- No projection module changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/__init__.py`

### Steps

1. Replace the whole file so that it reads exactly:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Read-only views of a run record: graphs, provenance, divergence, narration, summary."""

from .divergence import all_divergences, first_divergence
from .graph import RunGraph, TopologyGraph, run_graph, topology_graph
from .narration import NarrationLine, NarrationSummary, narrate, narration_summary
from .provenance import decisions_between, explain_producer, trace_ancestry, view_at
from .summary import run_name, terminal_output

__all__ = [
    "all_divergences",
    "first_divergence",
    "RunGraph",
    "TopologyGraph",
    "run_graph",
    "topology_graph",
    "NarrationLine",
    "NarrationSummary",
    "narrate",
    "narration_summary",
    "decisions_between",
    "explain_producer",
    "trace_ancestry",
    "view_at",
    "run_name",
    "terminal_output",
]
```

2. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/record/projections/__init__.py`.

### Content assertions

- `grep -qE '^from \.' src/substrate/record/projections/__init__.py` returns 0.
- `grep -qxF '__all__ = [' src/substrate/record/projections/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.record.projections as p; assert len(p.__all__) == 16 == len(set(p.__all__)); assert all(getattr(p, n) is getattr(substrate, n) for n in p.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/projections/__init__.py`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/ tests/command_line/ tests/test_public_api.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

`projections/__init__.py` states the 16 projection names, and every command above returns 0.

## notes

- Inventory instances Z2 (docstring-only `__init__.py`) and D2 (its docstring cites decision D-8).
- `projections/` stays a package: it holds five modules (plan, "Packages: kept only where a folder holds several modules"). The layers contract puts `substrate.record.projections` in one layer; its `__init__` importing its own children stays inside it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
