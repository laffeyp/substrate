# Sprint 028 — finish `view/definition.py`: it holds `ViewName`

---
id: 028
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `ViewName` from `src/substrate/_support/names.py` to `src/substrate/view/definition.py`, and give that module its one-sentence docstring. `_support/names.py` re-exports `ViewName`. The checkable property: `ViewName` is defined once, in `view/definition.py`, and that module imports nothing from `_support`.

## prerequisites

- 027

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/view/definition.py`
- `src/substrate/_support/names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `view/` imports only `event/`, `utils` and itself, so `_support.names` → `view.definition` closes no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/definition.py`
- `src/substrate/_support/names.py`

### Edits

`src/substrate/view/definition.py`, lines 3–16 as card 026 leaves them, old:

```python
"""View handle (r4:908). Split out of declaration.py."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from .._support.names import ViewName as ViewName
from ..event import Event, Subscription


@runtime_checkable
class ViewShape(Protocol):
```

New:

```python
"""The View declaration, the name it carries, and the shape of the object it makes."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType, Protocol, runtime_checkable

from ..event import Event, Subscription

ViewName = NewType("ViewName", str)


@runtime_checkable
class ViewShape(Protocol):
```

`src/substrate/_support/names.py`, line 7 as card 024 leaves it, old:

```python
from ..utils import kebab
```

New:

```python
from ..utils import kebab
from ..view.definition import ViewName
```

`src/substrate/_support/names.py`, lines 19–20 as card 024 leaves them, old:

```python
TriggerId = _NewType("TriggerId", str)
ViewName = _NewType("ViewName", str)
```

New:

```python
TriggerId = _NewType("TriggerId", str)
```

### Content assertions

- `grep -q '^ViewName = NewType("ViewName", str)$' src/substrate/view/definition.py` returns 0
- `sh -c '! grep -q "_support" src/substrate/view/definition.py'` returns 0
- `sh -c '! grep -q "^ViewName = " src/substrate/_support/names.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/view/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "view/definition.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py tests/kernel/test_failure_frames.py tests/library/test_joins.py tests/record/test_record_read_model.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`view/definition.py` meets the form, the old path gives the same `ViewName`, and the checks return 0.

## notes

`docs/api.md` line 688 still says `substrate._support.names`; the closing cards change `docs/api.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
