# Sprint 030 — finish `trigger/definition.py`: it holds `TriggerId` and `always`

---
id: 030
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `TriggerId` and `always` from `src/substrate/_support/names.py` to `src/substrate/trigger/definition.py`, put all of that module's imports at its top, and give it its one-sentence docstring. `_support/names.py` re-exports the two. The checkable property: each is defined once, in `trigger/definition.py`, and that module has no `noqa: E402`.

## prerequisites

- 010, 028, 029

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`" and "Docstrings"
- `src/substrate/trigger/definition.py`
- `src/substrate/_support/names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `always.__name__` is still `"always"`, so `Trigger.id` derives the same ids
- `trigger/definition.py` reaches `encoding`, `utils`, `event`, `route`, `predicate.definition`, `producer.definition` and `_support.kinds`, none of which imports `_support.names`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/definition.py`
- `src/substrate/_support/names.py`

### Edits

`src/substrate/trigger/definition.py`, lines 3–25, old:

```python
"""Firing policies and cooldowns (kernel §6; technical §10).

A firing policy decides, given a satisfying event, whether the Trigger fires now and
under what `firing_key`. PerKey extraction is canonically encoded before dedup so
behavior is implementation-stable (technical §10). Cooldowns are logical by default
(append-counted); wall-clock is opt-in and demotes the replay ceiling to 3(b).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from msgspec import Struct

from .._support.encoding import canonical_bytes
from .._support.names import TriggerId, always, kebab
from .context import Ctx
from ..event import Event
from ..predicate.definition import Predicate


class Logical(Struct, frozen=True):
```

New:

```python
"""Trigger, the firing policies that decide when it fires, and the cooldowns between firings."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass as _dataclass
from enum import StrEnum
from typing import Any, NewType

from msgspec import Struct

from ..encoding import canonical_bytes
from .context import Ctx
from ..event import Event
from ..predicate.definition import Predicate
from ..producer.definition import Producer
from ..utils import kebab

TriggerId = NewType("TriggerId", str)


def always(_c):  # type: ignore[no-untyped-def]
    return True


class Logical(Struct, frozen=True):
```

`src/substrate/trigger/definition.py`, lines 101–113 of the file before this card, old:

```python
FiringPolicy = Once | PerEvent | PerKey | WhileTrue


from enum import StrEnum  # noqa: E402

from ..producer.definition import Producer  # noqa: E402


from dataclasses import dataclass as _dataclass  # noqa: E402


@_dataclass(frozen=True)
class Trigger[E, In]:
```

New:

```python
FiringPolicy = Once | PerEvent | PerKey | WhileTrue


@_dataclass(frozen=True)
class Trigger[E, In]:
```

`src/substrate/_support/names.py`, lines 3–8 as card 028 leaves them, old:

```python
from typing import NewType as _NewType

from ..producer.definition import ProducerKind
from ..route.route import RouteId
from ..utils import kebab
from ..view.definition import ViewName
```

New:

```python
from ..producer.definition import ProducerKind
from ..route.route import RouteId
from ..trigger.definition import TriggerId, always
from ..utils import kebab
from ..view.definition import ViewName
```

`src/substrate/_support/names.py`, lines 18–29, the end of the file as card 028 leaves it, old:

```python
]

TriggerId = _NewType("TriggerId", str)


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def always(_c):  # type: ignore[no-untyped-def]
    return True
```

New:

```python
]


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__
```

### Content assertions

- `grep -q "^def always" src/substrate/trigger/definition.py` returns 0
- `sh -c '! grep -qE "_support|E402" src/substrate/trigger/definition.py'` returns 0
- `sh -c '! grep -qE "^(def always|TriggerId = )" src/substrate/_support/names.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/trigger/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "trigger/definition.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py tests/kernel/test_liveness.py tests/kernel/test_to_registration.py tests/kernel/test_robustness_storage_and_cooldown.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`trigger/definition.py` meets the form, the old path gives the same two names, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
