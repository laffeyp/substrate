---
id: 076
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 076 — the faces of `predicate/` and `view/` state the new forms

## scope

`predicate/__init__.py` takes `Predicate` and `completed` from `predicate/predicate.py`. `view/__init__.py` takes `View`, `ViewName` and `ViewShape` from `view/view.py` and exports the four new standard Views and `InstanceCounts`. Every name either face has today stays.

## prerequisites

- 065 (empties `view/definition.py`)
- 071 (adds the standard Views)
- 074 (empties `predicate/definition.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/predicate/__init__.py`
- `src/substrate/predicate/predicate.py`
- `src/substrate/view/__init__.py`
- `src/substrate/view/view.py`
- `src/substrate/view/standard.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Neither face loses a name.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/__init__.py`
- `src/substrate/view/__init__.py`

### Edits

**`src/substrate/predicate/__init__.py`**, lines 3–7, the rest of the file. Old:

```python
"""The Predicate part: the Predicate type and the `completed` combinator."""

from .definition import Predicate, completed

__all__ = ["Predicate", "completed"]
```

New:

```python
"""The Predicate part: the rule a Trigger or a policy asks, and the `completed` rule."""

from .predicate import Predicate, completed

__all__ = ["Predicate", "completed"]
```

**`src/substrate/view/__init__.py`**, lines 3–25, the rest of the file. Old:

```python
"""The View part: the View declaration and the standard Views."""

from .definition import View, ViewName, ViewShape
from .standard import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
)

__all__ = [
    "View",
    "ViewName",
    "ViewShape",
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
]
```

New:

```python
"""The View part: the View and the standard Views."""

from .standard import (
    BufferView,
    InstanceCounts,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
    kind_count,
    kind_latest,
    producer_buffer,
    started_completed_counts,
)
from .view import View, ViewName, ViewShape

__all__ = [
    "View",
    "ViewName",
    "ViewShape",
    "BufferView",
    "InstanceCounts",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
    "kind_count",
    "kind_latest",
    "producer_buffer",
    "started_completed_counts",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate import predicate, view; raise SystemExit(len(view.__all__) != 14 or view.View.__module__ != 'substrate.view.view' or predicate.Predicate.__module__ != 'substrate.predicate.predicate')"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/__init__.py src/substrate/view/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/__init__.py src/substrate/view/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/predicate tests/view tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a package states its public names, from the modules that define them.

## done criteria

Both faces name the new modules, and the four new standard Views are public in `substrate.view`.

## notes

`always` is the default of `Trigger.when` and no author writes it, so the face leaves it out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
