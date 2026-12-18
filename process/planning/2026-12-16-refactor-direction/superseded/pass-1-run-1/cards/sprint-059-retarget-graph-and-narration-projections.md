# Sprint 059 — `record/projections/graph.py` and `record/projections/narration.py` leave `_support`

```yaml
---
id: 059
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/record/projections/graph.py` and the two in `src/substrate/record/projections/narration.py` that name `substrate._support`, so they name `substrate.event` and `substrate.limits`. The property to check: neither file contains `_support`.

## prerequisites

- 002 (the kind vocabulary in `substrate.event`), 003 (`substrate.limits`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/projections/graph.py` (218 lines)
- `src/substrate/record/projections/narration.py` (239 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one line in `graph.py`, two in `narration.py`.
- In `graph.py`, line 28, `from ...event import ProducerRef`, and in `narration.py`, line 44, `from ...event import Event, ProducerRef`, stay as their own statements.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/graph.py`
- `src/substrate/record/projections/narration.py`

### Steps

1. In `src/substrate/record/projections/graph.py`, change line 16, the first line of a twelve-line import. Its ten names (`PRODUCER_CANCELLED`, `PRODUCER_COMPLETED`, `PRODUCER_FAILED`, `PRODUCER_STARTED`, `RUN_FINALISED`, `RUN_STARTED`, `TERMINATION_MATCHED`, `TRIGGER_FIRED`, `RunFailureReason`, `RunStatus`) and its `)` on line 27 stay.

   Old:

```python
from ..._support.kinds import (
```

   New:

```python
from ...event import (
```

2. In `src/substrate/record/projections/narration.py`, change lines 15–16. Line 16 is the first line of a fourteen-line import; its twelve names (from `INJECTION_APPLIED` to `TRIGGER_FIRED`) and its `)` on line 29 stay.

   Old:

```python
from ..._support.limits import INITIAL_TRIGGER_ID
from ..._support.kinds import (
```

   New:

```python
from ...limits import INITIAL_TRIGGER_ID
from ...event import (
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py"` returns 0.
- `grep -c '^from ...event import' src/substrate/record/projections/graph.py` prints `2`.
- `grep -c '^from ...limits import INITIAL_TRIGGER_ID$' src/substrate/record/projections/narration.py` prints `1`.
- `grep -c '^from ...event import' src/substrate/record/projections/narration.py` prints `2`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event as e, substrate.limits as m, substrate.record.projections.graph as g, substrate.record.projections.narration as n; assert g.RunStatus is e.RunStatus and g.RunFailureReason is e.RunFailureReason and n.INITIAL_TRIGGER_ID is m.INITIAL_TRIGGER_ID and n.PRODUCER_EMITTED_INVALID == e.PRODUCER_EMITTED_INVALID"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/projections/graph.py src/substrate/record/projections/narration.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_graph.py tests/record/test_narrate.py tests/record/test_runs_on_a_record.py tests/record/test_record_sources_agree.py -q`

## observation contract

- No record changes by design; both files only read a record. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- Each file then has two imports from `...event`: the kinds, and the `ProducerRef` line that was already there. They are left as two statements so that each change is one line.
- `substrate.record.projections` is in the third layer of the import contract; `substrate.event` and `substrate.limits` are in the bottom layer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
