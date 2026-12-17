# Sprint 112 — `topology/builder.py` and `topology/join.py` import the parts by package path

```yaml
---
id: 112
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `93d58d4c` as sprints 020, 040, 046, 051 and 052 leave it.

## scope

Change the imports in `src/substrate/topology/builder.py` (two lines) and `src/substrate/topology/join.py` (two lines) that name `.definition` or `.context` modules of the Producer, Trigger and View packages, so each names the package. The property to check: neither file names `producer.definition`, `trigger.context` or `view.definition`.

## prerequisites

- 020 (`join.py` reads `from ..trigger.context import Ctx, TriggerContext`)
- 046 (`View` in `substrate.view`), 051 (`Producer` in `substrate.producer`), 052 (`Ctx`, `TriggerContext` in `substrate.trigger`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/builder.py` (71 lines)
- `src/substrate/topology/join.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the four import lines below change. `__all__ = ["Join"]` in `join.py` stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/builder.py`
- `src/substrate/topology/join.py`

### Steps

1. In `src/substrate/topology/builder.py`, change lines 10 and 14 (lines 11–13 between them stay).

   Old:

```python
from ..producer.definition import Producer
from ..route import Route
from ..termination.policy import TerminationPolicy
from ..trigger import Trigger
from ..view.definition import View
```

   New:

```python
from ..producer import Producer
from ..route import Route
from ..termination.policy import TerminationPolicy
from ..trigger import Trigger
from ..view import View
```

2. In `src/substrate/topology/join.py`, change two consecutive lines.

   Old:

```python
from ..trigger.context import Ctx, TriggerContext
from ..view.definition import View
```

   New:

```python
from ..trigger import Ctx, TriggerContext
from ..view import View
```

### Content assertions

- `sh -c "! grep -qE '(producer|trigger|view|predicate)\.(definition|context|standard)' src/substrate/topology/builder.py src/substrate/topology/join.py"` returns 0.
- `grep -c '^from ..producer import Producer$' src/substrate/topology/builder.py` prints `1`.
- `grep -c '^from ..view import View$' src/substrate/topology/builder.py` prints `1`.
- `grep -c '^from ..trigger import Ctx, TriggerContext$' src/substrate/topology/join.py` prints `1`.
- `grep -c '^from ..view import View$' src/substrate/topology/join.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/builder.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/builder.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/builder.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/topology/test_builder_equivalence.py tests/library/test_joins.py tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import Producer, the Trigger's context and View from their packages, and every command above returns 0.

## notes

- `substrate.topology.join` is one layer above the core in the import contract; `substrate.trigger` and `substrate.view` import only bottom-layer modules.
- `topology/builder.py` already imports `Trigger` from the package `substrate.trigger`; this card puts its Producer and View imports on the same footing.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
