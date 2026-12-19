---
id: 147
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 147 — the Runtime and the run graph read the new paths

## scope

`topology/runtime.py` takes `RunResult`, `RunStatus` and `CURRENT_RUNTIME` from where they are defined. `record/projections/graph.py` takes `RunStatus` from `bus/phase.py`. Of the modules that stay after pass 6, only `topology/runtime.py` then imports anything of `runtime/`: the outside events, which pass 6 removes.

## prerequisites

- 134 (creates `topology/runtime.py`)
- 138 (changes `topology/runtime.py`)
- 146 (creates `topology/run_result.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/runtime.py`
- `src/substrate/topology/run_result.py`
- `src/substrate/bus/phase.py`
- `src/substrate/record/projections/graph.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `RunGraph.status` is the same `RunStatus`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/runtime.py`
- `src/substrate/record/projections/graph.py`

### Edits

**`src/substrate/topology/runtime.py`**, the import of the phase. Old:

```python
from ..bus.phase import RunPhase
```

New:

```python
from ..bus.phase import RunPhase, RunStatus
```

**`src/substrate/topology/runtime.py`**, the import of the result, as card 134 writes it. Old:

```python
from ..runtime.run_result import CURRENT_RUNTIME, RunResult, RunStatus
from ..termination.terminator import Terminator
```

New:

```python
from ..termination.terminator import Terminator
```

**`src/substrate/topology/runtime.py`**, the last import before the type-checking block. Old:

```python
from .run_start import initial_start, restore_run
```

New:

```python
from .run_result import CURRENT_RUNTIME, RunResult
from .run_start import initial_start, restore_run
```

**`src/substrate/record/projections/graph.py`**, lines 26–28. Old:

```python
from ...event.lifecycle import RunFailureReason, TriggerFired
from ...runtime.run_result import RunStatus
from ...termination.policy import Decision
```

New:

```python
from ...bus.phase import RunStatus
from ...event.lifecycle import RunFailureReason, TriggerFired
from ...termination.policy import Decision
```

### Content assertions

- `sh -c '! git grep -nE "runtime\.run_result|runtime\.execution" -- src/substrate/topology src/substrate/bus src/substrate/record src/substrate/trigger src/substrate/termination'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/runtime.py src/substrate/record/projections/graph.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/runtime.py src/substrate/record/projections/graph.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/record/projections tests/runtime/test_runtime.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: the run record's projections read the Bus, a layer below them.

## done criteria

No module of the parts imports an old path of the run.

## notes

`graph.py` belongs to the group `record`, whose deck says `run` moves `RunStatus`. `lint-imports` runs because the card changes which layer the projection reads. `src/substrate/__init__.py` moves in card 158; `producer/embedded.py`, `conformance/` and `topologies/` keep the old path, which works until pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
