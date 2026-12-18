# Sprint 019 — the view modules import `names` and the kind vocabulary from their new places

```yaml
---
id: 019
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 002 and 004 leave it.

## scope

Change the imports in `src/substrate/view/definition.py` (one) and `src/substrate/view/standard.py` (two) that name `substrate._support`, so they name `substrate.names` and `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 002 (the kind vocabulary is in `substrate.event`)
- 004 (`substrate.names` exists)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/definition.py`
- `src/substrate/view/standard.py` (121 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. NOTE 9 in `view/definition.py` stays word for word where it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/definition.py`
- `src/substrate/view/standard.py`

### Steps

1. In `src/substrate/view/definition.py`:

   Old:

```python
from .._support.names import ViewName
```

   New:

```python
from ..names import ViewName
```

2. In `src/substrate/view/standard.py`, change the first line of the import at lines 19–24 and the whole of line 25.

   Old:

```python
from .._support.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from .._support.names import ViewName, kebab
```

   New:

```python
from ..event import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..names import ViewName, kebab
```

   Line 18, `from ..event import Event, Subscription`, stays as it is.

### Content assertions

- `grep -c '^from ..names import ViewName$' src/substrate/view/definition.py` prints `1`.
- `grep -c '^from ..names import ViewName, kebab$' src/substrate/view/standard.py` prints `1`.
- `grep -c '^from ..event import' src/substrate/view/standard.py` prints `2`.
- `sh -c "! grep -q '_support' src/substrate/view/definition.py src/substrate/view/standard.py"` returns 0.
- `grep -c '^# NOTE:' src/substrate/view/definition.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/definition.py src/substrate/view/standard.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/definition.py src/substrate/view/standard.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/definition.py src/substrate/view/standard.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/library/test_joins.py tests/record/test_record_sources_agree.py tests/kernel/test_input_isolation.py -q`

## observation contract

- No record changes by design; `kind_buffer` derives its view name from the same `kebab`. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither view module names `_support`, and every command above returns 0.

## notes

- `substrate.view.standard` is one layer above the definitions in the import contract; `substrate.event` and `substrate.names` are below it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
