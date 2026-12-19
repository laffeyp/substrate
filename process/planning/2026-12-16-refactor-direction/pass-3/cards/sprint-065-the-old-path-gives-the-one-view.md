---
id: 065
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 065 — the old path gives the one View

## scope

`view/definition.py` defines nothing and gives `View`, `ViewName` and `ViewShape` from `view/view.py`, so every importer has the one class. `tests/topology/test_joins.py` takes the View from the new path and folds its events into `view.for_new_run()` in place of the projection `view.make()` returns.

## prerequisites

- 064 (creates `view/view.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/definition.py`
- `src/substrate/view/view.py`
- `src/substrate/topology/definition.py`, lines 137–144
- `src/substrate/trigger/context.py`
- `tests/topology/test_joins.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `to_registration()` still registers what `view.make()` returns, and `Ctx` still decodes it; card 068 changes both at once.
- The run records do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/definition.py`
- `tests/topology/test_joins.py`

### Edits

**`src/substrate/view/definition.py`**, lines 3–36, the rest of the file. Old:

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
    subscription: Subscription
    deterministic: bool

    def update(self, event: Event) -> None: ...
    def value(self) -> object: ...


# NOTE: To me, the view is connected to a bus always, by the Topology. Why then is the bus not a
# parameter of the view class? Elsewhere, is the view a parameter of the Bus?
@dataclass(frozen=True)
class View[T]:
    name: ViewName
    make: Callable[[], Any]
    decode: Callable[[Any], T]
    namespace: str | None = None

    @property
    def wire_name(self) -> ViewName:
        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")
```

New:

```python
"""The old path of `view/view.py`, deprecated and kept for the modules that still import it."""

from .view import View, ViewName, ViewShape

__all__ = ["View", "ViewName", "ViewShape"]
```

**`tests/topology/test_joins.py`**, lines 14–15. Old:

```python
from substrate.view.definition import View, ViewName
from substrate.view.standard import KindBuffer, kind_buffer
```

New:

```python
from substrate.view.standard import KindBuffer, kind_buffer
from substrate.view.view import View, ViewName
```

**`tests/topology/test_joins.py`**, line 45. Old:

```python
    live = view.make()
```

New:

```python
    live = view.for_new_run()
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.view import definition as old, view as new; raise SystemExit(old.View is not new.View or old.ViewName is not new.ViewName or old.ViewShape is not new.ViewShape)"`
- `sh -c '! grep -n "view.make()" tests/topology/test_joins.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/definition.py tests/topology/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/definition.py tests/topology/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/topology tests/producer tests/runtime/test_failure_frames.py tests/runtime/test_robustness_failures.py tests/runtime/test_input_isolation.py tests/record/test_blob_claim_check.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: one class, where there were two for one card.
- 21: the test reads the View as a run does.

## done criteria

`substrate.view.definition.View` is the class of `view/view.py`.

## notes

The `NOTE` is comment 9, and the plan answers it with the one class. Its question about the Bus is answered by the Topology holding both, which the group `run` writes.

A View now calls `make` when it is declared as well as when a run starts, so a `make` that raises does so at the declaration. Every `make` in both repositories was read: each builds a projection that only sets its own fields, from names defined above it.

Until card 068, `Ctx` decodes the value of the fresh View once more in `test_joins.py`. Both decoders there, `kind_buffer`'s and `tuple`, give back a value they have already decoded, so the tests read the same.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
