---
id: 074
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 074 — the old path gives the Predicate, and the alias goes

## scope

`predicate/definition.py` defines nothing and gives `Predicate` and `completed` from `predicate/predicate.py`; the type alias is gone. `test_trigger_import_orders_and_exports` in `tests/topology/test_typed_topology.py` names the new modules and no longer expands the alias.

## prerequisites

- 061 (creates `producer/producer.py`)
- 067 (creates `predicate/predicate.py`)
- 073 (creates `trigger/trigger.py`, which no longer reads the alias)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/predicate/definition.py`
- `src/substrate/predicate/predicate.py`
- `src/substrate/trigger/trigger.py`
- `src/substrate/trigger/__init__.py`
- `tests/topology/test_typed_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.predicate.definition import Predicate, completed` keeps working.
- The test keeps its name, its eight cases and its check of the face's twelve names.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/definition.py`
- `tests/topology/test_typed_topology.py`

### Edits

**`src/substrate/predicate/definition.py`**, lines 3–37, the rest of the file. Old:

```python
"""The Predicate type alias, a callable from Ctx to bool, and the `completed` combinator."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from ..event.kinds import PRODUCER_COMPLETED

if TYPE_CHECKING:
    from ..producer.definition import Producer
    from ..termination.policy import TermContext
    from ..trigger.context import Ctx


# NOTE: This seems a little odd to me here. What does this export? Complete it? Why doesn't it
# export an actual predicate? .... Whatever is in this file, this is not what a predicate is..... A
# predicate is a rule over a year. This is like a type and a function... Nothing is modeled here
# that is an actual predicate As far as I can tell....

type Predicate[E] = Callable[[Ctx[E]], bool]


def completed(p: "Producer[Any, Any]") -> Callable[[TermContext], bool]:

    def when(context: TermContext) -> bool:
        event = context.event
        return (
            event is not None
            and event.kind == PRODUCER_COMPLETED
            and isinstance(event.payload, dict)
            and event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
```

New:

```python
"""The old path of `predicate/predicate.py`, deprecated and kept for the modules that import it."""

from .predicate import Predicate, completed

__all__ = ["Predicate", "completed"]
```

**`tests/topology/test_typed_topology.py`**, line 22. Old:

```python
from substrate.producer.definition import Producer
```

New:

```python
from substrate.producer.producer import Producer
```

**`tests/topology/test_typed_topology.py`**, lines 42–45. Old:

```python
        "substrate.predicate.definition",
        "substrate.trigger.context",
        "substrate.trigger.definition",
        "substrate.trigger",
```

New:

```python
        "substrate.predicate.predicate",
        "substrate.trigger.context",
        "substrate.trigger.trigger",
        "substrate.trigger",
```

**`tests/topology/test_typed_topology.py`**, lines 54–58. Old:

```python
import types
from pathlib import Path
from typing import get_args, get_origin

source = Path(sys.argv[1])
```

New:

```python
import types
from pathlib import Path

source = Path(sys.argv[1])
```

**`tests/topology/test_typed_topology.py`**, lines 69–72 before the edit above. Old:

```python
predicate = importlib.import_module("substrate.predicate.definition")
definition = importlib.import_module("substrate.trigger.definition")
assert Path(context.__file__).resolve() == source / "substrate/trigger/context.py"
assert Path(definition.__file__).resolve() == source / "substrate/trigger/definition.py"
```

New:

```python
predicate = importlib.import_module("substrate.predicate.predicate")
trigger = importlib.import_module("substrate.trigger.trigger")
assert Path(context.__file__).resolve() == source / "substrate/trigger/context.py"
assert Path(trigger.__file__).resolve() == source / "substrate/trigger/trigger.py"
```

**`tests/topology/test_typed_topology.py`**, lines 79–88 before the edits above. Old:

```python
for name in expected:
    owner = owners.get(name, definition)
    value = getattr(facade, name)
    assert value is getattr(owner, name)
    assert facade.__dict__[name] is value
predicate.Ctx = context.Ctx
arguments, result = get_args(predicate.Predicate.__value__)
assert get_origin(arguments[0]) is context.Ctx
assert result is bool
try:
```

New:

```python
for name in expected:
    owner = owners.get(name, trigger)
    value = getattr(facade, name)
    assert value is getattr(owner, name)
    assert facade.__dict__[name] is value
try:
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate; from substrate.predicate import definition as old, predicate as new; raise SystemExit(old.Predicate is not new.Predicate or old.completed is not new.completed or substrate.Predicate is not new.Predicate)"`
- `sh -c '! git grep -nE "^type Predicate" -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/definition.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/definition.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/predicate tests/topology tests/record tests/topologies tests/examples tests/test_structure.py` returns 0

## observation contract

None beyond the tests; `tests/record` and `tests/topologies` run topologies that end on `completed`.

## rules

- 11: the alias, which nothing reads, is deleted.
- 12: one `completed`, where there were two since card 067.

## done criteria

`substrate.predicate.definition.Predicate` is the class, in every import order.

## notes

The `NOTE` is comment 10, and the class is its answer.

Four lines of the test go because the thing they expand, the alias, goes (C12): they asked whether a Predicate takes a `Ctx` and returns a `bool`. `tests/predicate/test_predicate.py` asks a Predicate for its answer, and `test_four_wiring_mistakes_rejected_by_mypy` holds the type of `when`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
