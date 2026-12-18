# Sprint 029 — finish `trigger/context.py`: it holds `TriggerContext`

---
id: 029
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `TriggerContext` from `src/substrate/_support/contracts.py` to `src/substrate/trigger/context.py`, beside `Ctx`, and move that module's import of `Slot` from inside `__getitem__` to its top. `_support/contracts.py` re-exports `TriggerContext` and then defines nothing. The checkable property: `TriggerContext` is defined once, in `trigger/context.py`, and that module has no import inside a function.

## prerequisites

- 023, 026, 028

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Tooling, as installed"
- `src/substrate/trigger/context.py`
- `src/substrate/_support/contracts.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `trigger/__init__.py` does not change here; card 048 adds `TriggerContext` to it, and `tests/kernel/test_typed_topology.py` asserts its exact names until then
- `trigger/context.py` imports `event` and `route` at run time; `route` imports only `utils`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/context.py`
- `src/substrate/_support/contracts.py`

### Edits

`src/substrate/trigger/context.py`, lines 7–18, old:

```python
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import ProducerRef

if TYPE_CHECKING:
    from ..route import Slot
    from ..view.definition import View


class Ctx[E]:
```

New:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import Event, ProducerRef
from ..route import Slot

if TYPE_CHECKING:
    from ..view.definition import View, ViewShape


@dataclass(frozen=True)
class TriggerContext:
    event: Event
    views: Mapping[str, ViewShape]
    staged: Mapping[str, Any]


class Ctx[E]:
```

`src/substrate/trigger/context.py`, lines 42–45 of the file before this card, old:

```python
    def __getitem__(self, key: Any) -> Any:
        from ..route import Slot

        if isinstance(key, Slot):
```

New:

```python
    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, Slot):
```

Replace the whole of `src/substrate/_support/contracts.py`. As card 026 leaves it, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Structural protocols the user implements: the shapes of the two kernel primitives (ProducerShape,
ViewShape).

These are typing.Protocol so user code satisfies them by shape, not inheritance
(design spec §9.6: factory returns a callable; no class hierarchy required). Signatures
mirror technical spec §16. Producer and View are kernel primitives the runtime drives
directly.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ..event import Event
from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape
from ..view.definition import ViewShape

__all__ = [
    "EmbeddedShape",
    "ProducerFactory",
    "ProducerShape",
    "TriggerContext",
    "ViewShape",
]


@dataclass(frozen=True)
class TriggerContext:
    event: Event
    views: Mapping[str, ViewShape]
    staged: Mapping[str, Any]
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the Producer and View shapes and `TriggerContext` from their homes."""

from __future__ import annotations

from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape
from ..trigger.context import TriggerContext
from ..view.definition import ViewShape

__all__ = [
    "EmbeddedShape",
    "ProducerFactory",
    "ProducerShape",
    "TriggerContext",
    "ViewShape",
]
```

### Content assertions

- `grep -q "^class TriggerContext:" src/substrate/trigger/context.py` returns 0
- `sh -c '! grep -qE "^(class|def) " src/substrate/_support/contracts.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/context.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/context.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/context.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "trigger/context.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py tests/kernel/test_routes.py tests/library/test_joins.py tests/kernel/test_runtime.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`trigger/context.py` meets the form, the old path gives the same `TriggerContext`, and the checks return 0.

## notes

The module's docstring already meets the form and stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
