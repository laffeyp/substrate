# Sprint 032 — finish `topology/definition.py`: it holds `_wire_kind`

---
id: 032
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `_wire_kind` from `src/substrate/_support/names.py` to `src/substrate/topology/definition.py`, drop that module's unused import of `always`, take its other imports from their homes, and give it its one-sentence docstring. `_support/names.py` re-exports `_wire_kind` and then defines nothing. The checkable property: `_wire_kind` is defined once, in `topology/definition.py`, and that module imports nothing from `_support`.

## prerequisites

- 002, 012, 030, 031

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/topology/definition.py`
- `src/substrate/_support/names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `Topology.to_registration()` gives the same Registration and raises the same errors with the same text
- after this card no module under `topology/` imports `_support.names`, so `_support.names` → `topology.definition` closes no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/definition.py`
- `src/substrate/_support/names.py`

### Edits

`src/substrate/topology/definition.py`, lines 3–44, old:

```python
# ─────────────────────────────────────────────────────────────────────────────
# Fragment, Initial, Topology, and translation helpers — merged from
# declaration.py (r4:912-917). The declaration holds no run state: a fresh View
# and a fresh firing policy are minted per run, so one declaration runs many times.
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

from typing import Any

from .._support.contracts import EmbeddedShape
from .registration import (
    InitialReg,
    ProducerKindReg,
    Registration,
    RegistrationError,
    RouteReg,
    TriggerReg,
)
from ..termination.policy import quiescence

from dataclasses import dataclass as _dc, field as _field, replace as _replace
from enum import Enum as _Enum

import msgspec as _msgspec

from .._support.kinds import is_reserved as _is_reserved
from .._support.names import _wire_kind
from .._support.errors import describe_error as _describe_error
from ..event import Subscription as _Subscription
from .._support.names import always as _always_pred  # noqa: F401  (re-export stability)
from ..producer.definition import Body as _Body, Producer as _Producer
from ..route import Route as _Route
from ..trigger.context import Ctx as _Ctx
from ..trigger import (
    Logical as _Logical,
    PerEvent as _PerEvent,
    Trigger as _Trigger,
    WallClock as _WallClock,
    WhileTrue as _WhileTrue,
)
from ..view.definition import View as _View
```

New:

```python
"""Topology, Initial and Fragment: the declaration of a run, and its lowering to a Registration."""

from __future__ import annotations

from dataclasses import dataclass as _dc, field as _field, replace as _replace
from enum import Enum as _Enum
from typing import Any

import msgspec as _msgspec

from ..event import Subscription as _Subscription
from ..event.kinds import is_reserved as _is_reserved
from ..exceptions import RegistrationError
from ..producer.definition import Body as _Body, EmbeddedShape, Producer as _Producer
from ..route import Route as _Route
from ..termination.policy import quiescence
from ..trigger import (
    Logical as _Logical,
    PerEvent as _PerEvent,
    Trigger as _Trigger,
    WallClock as _WallClock,
    WhileTrue as _WhileTrue,
)
from ..trigger.context import Ctx as _Ctx
from ..utils import describe_error as _describe_error
from ..view.definition import View as _View
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg
```

`src/substrate/topology/definition.py`, lines 181–184 of the file before this card, old:

```python
        return reg


def _fixed_factory(start: Any) -> Any:
```

New:

```python
        return reg


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def _fixed_factory(start: Any) -> Any:
```

Replace the whole of `src/substrate/_support/names.py`. As card 030 leaves it, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from ..producer.definition import ProducerKind
from ..route.route import RouteId
from ..trigger.definition import TriggerId, always
from ..utils import kebab
from ..view.definition import ViewName

__all__ = [
    "ProducerKind",
    "RouteId",
    "TriggerId",
    "ViewName",
    "_wire_kind",
    "always",
    "kebab",
]


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the identifier types and naming helpers from their homes."""

from __future__ import annotations

from ..producer.definition import ProducerKind
from ..route.route import RouteId
from ..topology.definition import _wire_kind
from ..trigger.definition import TriggerId, always
from ..utils import kebab
from ..view.definition import ViewName

__all__ = [
    "ProducerKind",
    "RouteId",
    "TriggerId",
    "ViewName",
    "_wire_kind",
    "always",
    "kebab",
]
```

### Content assertions

- `grep -q "^def _wire_kind" src/substrate/topology/definition.py` returns 0
- `sh -c '! grep -qE "_support|_always_pred" src/substrate/topology/definition.py'` returns 0
- `sh -c '! grep -qE "^(def|class) " src/substrate/_support/names.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topology/definition.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py tests/kernel/test_declaration_state_shared.py tests/kernel/test_external_event.py tests/topology/test_builder_equivalence.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`topology/definition.py` meets the form, `_support/names.py` only re-exports, and the checks return 0.

## notes

`tests/kernel/test_external_event.py` imports `RegistrationError` from `substrate.topology.definition`; the name stays bound there. The underscored import aliases stay: the module's body uses them throughout, and pass 1 keeps the bodies it finds.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
