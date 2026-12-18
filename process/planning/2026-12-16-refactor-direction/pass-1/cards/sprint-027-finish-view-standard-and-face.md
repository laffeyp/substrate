# Sprint 027 — finish `view/standard.py` and `view/__init__.py`

---
id: 027
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/view/standard.py` imports each name from its home, and it and `src/substrate/view/__init__.py` open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 001, 012, 026

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces" and "Docstrings"
- `src/substrate/view/standard.py`
- `src/substrate/view/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `view/__init__.py` exports the seven names it exports today, and `ViewName` and `ViewShape`, which code outside `view/` imports
- no View's fold changes

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/standard.py`
- `src/substrate/view/__init__.py`

### Edits

`src/substrate/view/standard.py`, lines 3–26, old:

```python
"""Standard Views — deterministic incremental projections over the bus (F-VIEW-2).

Each declares a Subscription; the writer's subscription index consults a View only on
matching events, and calls `update` synchronously in append-cycle step 3 (before any
Route or Predicate). `deterministic` declares participation in N-DET-1.
"""

from __future__ import annotations

from enum import StrEnum
from types import MappingProxyType
from typing import Any

import msgspec

from ..event import Event, Subscription
from .._support.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from .._support.names import ViewName, kebab
from .definition import View
```

New:

```python
"""The standard Views, which fold the events of a kind or a Producer into a value."""

from __future__ import annotations

from enum import StrEnum
from types import MappingProxyType
from typing import Any

import msgspec

from ..event import Event, Subscription
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..utils import kebab
from .definition import View, ViewName
```

`src/substrate/view/__init__.py`, lines 2–4, old:

```python
# Copyright (C) 2026 Peter Laffey

from .definition import View
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""The View part: the View declaration and the standard Views."""

from .definition import View, ViewName, ViewShape
```

`src/substrate/view/__init__.py`, lines 14–15 of the file before this card, old:

```python
__all__ = [
    "View",
```

New:

```python
__all__ = [
    "View",
    "ViewName",
    "ViewShape",
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/view/standard.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/standard.py src/substrate/view/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/standard.py src/substrate/view/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/view/standard.py src/substrate/view/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/standard.py src/substrate/view/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[view/standard.py] or [view/__init__.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py tests/library/test_joins.py tests/record/test_inspect.py tests/record/test_record_read_model.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
