# Sprint 023 — finish `route/route.py`: it holds `RouteId`

---
id: 023
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `RouteId` from `src/substrate/_support/names.py` to `src/substrate/route/route.py`, and take `kebab` from `utils.py`. `_support/names.py` re-exports `RouteId`. The checkable property: `RouteId` is defined once, in `route/route.py`, and that module imports nothing from `_support`.

## prerequisites

- 015, 022

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/route/route.py`
- `src/substrate/_support/names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- of `substrate`, `route/route.py` imports only `utils`, so `_support.names` → `route.route` closes no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/route/route.py`
- `src/substrate/_support/names.py`

### Edits

`src/substrate/route/route.py`, lines 7–17 as card 022 leaves them, old:

```python
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import msgspec

from .._support.names import RouteId, kebab


@dataclass(frozen=True)
class Slot[S]:
```

New:

```python
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType

import msgspec

from ..utils import kebab

RouteId = NewType("RouteId", str)


@dataclass(frozen=True)
class Slot[S]:
```

`src/substrate/_support/names.py`, line 5 as card 015 leaves it, old:

```python
from ..utils import kebab
```

New:

```python
from ..route.route import RouteId
from ..utils import kebab
```

`src/substrate/_support/names.py`, lines 18–20 as card 015 leaves them, old:

```python
TriggerId = _NewType("TriggerId", str)
RouteId = _NewType("RouteId", str)
ViewName = _NewType("ViewName", str)
```

New:

```python
TriggerId = _NewType("TriggerId", str)
ViewName = _NewType("ViewName", str)
```

### Content assertions

- `grep -q '^RouteId = NewType("RouteId", str)$' src/substrate/route/route.py` returns 0
- `sh -c '! grep -q "_support" src/substrate/route/route.py'` returns 0
- `sh -c '! grep -q "^RouteId = " src/substrate/_support/names.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/route/route.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/route/route.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/route/route.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "route/route.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_routes.py tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`route/route.py` meets the form, the old path gives the same `RouteId`, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
