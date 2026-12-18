# Sprint 020 — `trigger/definition.py` and `topology/join.py` leave `_support`

```yaml
---
id: 020
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 004, 005 and 009 leave it.

## scope

Change the two imports in `src/substrate/trigger/definition.py` and the one import in `src/substrate/topology/join.py` that name `substrate._support`, so they name `substrate.encoding`, `substrate.names` and `substrate.trigger.context`. The property to check: neither file contains `_support`.

## prerequisites

- 004 (`substrate.names`)
- 005 (`substrate.encoding`)
- 009 (`TriggerContext` is defined in `substrate.trigger.context`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger/definition.py` (136 lines)
- `src/substrate/topology/join.py` (66 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. The three `# noqa: E402` imports in the middle of `trigger/definition.py` (lines 104–109) stay where they are.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/definition.py`
- `src/substrate/topology/join.py`

### Steps

1. In `src/substrate/trigger/definition.py`, change lines 18–19.

   Old:

```python
from .._support.encoding import canonical_bytes
from .._support.names import TriggerId, always, kebab
```

   New:

```python
from ..encoding import canonical_bytes
from ..names import TriggerId, always, kebab
```

2. In `src/substrate/topology/join.py`, replace lines 27–28.

   Old:

```python
from substrate._support.contracts import TriggerContext
from ..trigger.context import Ctx
```

   New:

```python
from ..trigger.context import Ctx, TriggerContext
```

### Content assertions

- `grep -c '^from ..encoding import canonical_bytes$' src/substrate/trigger/definition.py` prints `1`.
- `grep -c '^from ..names import TriggerId, always, kebab$' src/substrate/trigger/definition.py` prints `1`.
- `grep -c '^from ..trigger.context import Ctx, TriggerContext$' src/substrate/topology/join.py` prints `1`.
- `sh -c "! grep -q '_support' src/substrate/trigger/definition.py src/substrate/topology/join.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/definition.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/definition.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/definition.py src/substrate/topology/join.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/library/test_joins.py tests/kernel/test_robustness_storage_and_cooldown.py -q`

## observation contract

- No record changes by design; `PerKey` dedups on the same canonical bytes and a Trigger's derived id comes from the same `kebab`. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- `tests/kernel/test_typed_topology.py` imports `substrate.trigger.definition` first and alone. Its imports after this card: `substrate.encoding` (which imports `substrate.limits`, `substrate.event`, `substrate.exceptions`), `substrate.names`, `substrate.trigger.context`, `substrate.event`, `substrate.predicate.definition`, `substrate.producer.definition`. None of them imports `substrate.trigger.definition`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
