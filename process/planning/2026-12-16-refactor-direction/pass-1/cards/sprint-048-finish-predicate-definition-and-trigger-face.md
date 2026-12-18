# Sprint 048 — finish `predicate/definition.py` and `trigger/__init__.py`

---
id: 048
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/predicate/definition.py` imports `Ctx` for type checking only, which ends the cycle between `predicate/` and `trigger/`, and `src/substrate/trigger/__init__.py` then imports its names at its top and drops `__getattr__`. The face keeps its eleven names and gains `TriggerContext`, which code outside `trigger/` imports, and `TriggerId`, the type of `Trigger.id`. The checkable property: `trigger/__init__.py` holds no function, and each of its names is bound when the package loads.

## prerequisites

- 012, 030

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"
- `src/substrate/predicate/definition.py`
- `src/substrate/trigger/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `trigger.__all__` is its eleven names of today, `TriggerContext` and `TriggerId`
- at run time `predicate/definition.py` imports only `event.kinds`, so it loads first whichever of `predicate` and `trigger` is asked for; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/definition.py`
- `src/substrate/trigger/__init__.py`

### Edits

`src/substrate/predicate/definition.py`, lines 3–19, old:

```python
"""Predicate combinators (r4:923) — the common forms a Trigger's `when` reads over `Ctx[E]`.

`Predicate[E]` is the callable type alias used by triggers. This module holds the host-language
callables an author composes them from. `completed(p)` is the one landed combinator;
`count_at_least` and the other named forms r4 anticipates land as their callers need them.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from .._support.kinds import PRODUCER_COMPLETED
from ..trigger.context import Ctx

if TYPE_CHECKING:
    from ..producer.definition import Producer
```

New:

```python
"""The Predicate type alias, a callable from Ctx to bool, and the `completed` combinator."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from ..event.kinds import PRODUCER_COMPLETED

if TYPE_CHECKING:
    from ..producer.definition import Producer
    from ..trigger.context import Ctx
```

`src/substrate/trigger/__init__.py`, lines 5–20, old:

```python
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..predicate.definition import Predicate as Predicate
    from .context import Ctx
    from .definition import (
        Cooldown as Cooldown,
        FiringPolicy as FiringPolicy,
        Logical as Logical,
        Once as Once,
        PerEvent as PerEvent,
        PerKey as PerKey,
        Trigger as Trigger,
        WallClock as WallClock,
        WhileTrue as WhileTrue,
    )
```

New:

```python
from ..predicate.definition import Predicate
from .context import Ctx, TriggerContext
from .definition import (
    Cooldown,
    FiringPolicy,
    Logical,
    Once,
    PerEvent,
    PerKey,
    Trigger,
    TriggerId,
    WallClock,
    WhileTrue,
)
```

`src/substrate/trigger/__init__.py`, lines 33–53, the end of the file before this card, old:

```python
    "FiringPolicy",
]


def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    if name == "Predicate":
        from ..predicate.definition import Predicate

        value: Any = Predicate
    elif name == "Ctx":
        from .context import Ctx

        value = Ctx
    else:
        from . import definition

        value = getattr(definition, name)
    globals()[name] = value
    return value
```

New:

```python
    "FiringPolicy",
    "TriggerContext",
    "TriggerId",
]
```

### Content assertions

- `sh -c '! grep -q "__getattr__" src/substrate/trigger/__init__.py'` returns 0
- `sh -c '! grep -q "_support" src/substrate/predicate/definition.py'` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.trigger as t; assert len(t.__all__) == 13 and all(n in vars(t) for n in t.__all__)"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/definition.py src/substrate/trigger/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/definition.py src/substrate/trigger/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/predicate/definition.py src/substrate/trigger/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/predicate/definition.py src/substrate/trigger/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "predicate/definition.py or trigger/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_liveness.py tests/kernel/test_to_registration.py tests/kernel/test_routes.py tests/library/test_joins.py tests/topology/test_builder_equivalence.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, and the checks return 0.

## notes

**Card 250 follows this card directly.** `tests/kernel/test_typed_topology.py:93-95` reads `Predicate.__value__`, which needs `Ctx` in the module's namespace and now raises `NameError`. Its lines 83–87 assert that the face names exactly the eleven. Card 250 puts `Ctx` there inside the test and adds the two new names to the list, so this card does not run that file. The `# NOTE:` comment in `predicate/definition.py` stays.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
