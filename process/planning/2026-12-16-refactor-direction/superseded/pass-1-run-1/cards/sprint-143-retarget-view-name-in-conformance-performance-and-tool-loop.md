# Sprint 143 — `conformance/performance.py` and the tool-loop topology take `ViewName` from `substrate.view`

```yaml
---
id: 143
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `src/` is that of `2f3fb7fc`, as card 064 leaves `src/substrate/conformance/performance.py` and card 068 leaves `src/substrate/topologies/tool_loop/topology.py`.

## scope

Change the one import of `ViewName` in `src/substrate/conformance/performance.py` and in `src/substrate/topologies/tool_loop/topology.py` from `substrate.names` to `substrate.view`. The property to check: neither file imports `ViewName` from `names`, and the `ViewName` each module holds is `substrate.view.ViewName`.

## prerequisites

- 064 (`performance.py` reads `from ..names import ViewName`)
- 068 (`tool_loop/topology.py` reads `from substrate.names import ViewName`)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/performance.py` (120 lines)
- `src/substrate/topologies/tool_loop/topology.py` (125 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change. NOTE in `performance.py` (two comment lines above `from __future__ import annotations`) stays word for word.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/performance.py`
- `src/substrate/topologies/tool_loop/topology.py`

### Steps

1. In `src/substrate/conformance/performance.py`, change line 51. Lines 49–50 (`from ..view import ViewShape`, `from ..view import View`) and line 52 stay.

   Old:

```python
from ..names import ViewName
```

   New:

```python
from ..view import ViewName
```

2. In `src/substrate/topologies/tool_loop/topology.py`, change line 25. Lines 26–33 stay.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/conformance/performance.py src/substrate/topologies/tool_loop/topology.py`.

### Content assertions

- `grep -c '^from ..view import ViewName$' src/substrate/conformance/performance.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' src/substrate/topologies/tool_loop/topology.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' src/substrate/conformance/performance.py src/substrate/topologies/tool_loop/topology.py"` returns 0.
- `grep -c '^# NOTE: This comment style above is insane.' src/substrate/conformance/performance.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, substrate.conformance.performance as p, substrate.topologies.tool_loop.topology as t; assert p.ViewName is v.ViewName and t.ViewName is v.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/performance.py src/substrate/topologies/tool_loop/topology.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/performance.py src/substrate/topologies/tool_loop/topology.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/conformance/performance.py src/substrate/topologies/tool_loop/topology.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_conformance.py tests/conformance/test_performance.py tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py -q`

## observation contract

- No record changes by design: the View names `v0`…`v9` and `results` are built by the same calls. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both modules import `ViewName` from the View module, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152). The tests are those cards 064 and 068 run for these files, without the adversarial-pair tests, which cover a file this card leaves alone.
- After this card `performance.py` has three `from ..view import` lines; merging them is not this card's concern.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
