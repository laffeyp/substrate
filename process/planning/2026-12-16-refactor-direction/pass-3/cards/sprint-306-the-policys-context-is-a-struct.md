---
id: 306
status: pending
phase: 3
pass_kind: functional
---

# Sprint 306 — the context a TerminationPolicy reads is a Struct

## scope

`TermContext`, which the `Terminator` makes for every event, is a frozen msgspec Struct like the `Event` it carries. Its fields, their names and their order do not change.

## prerequisites

- 130 (creates the `Terminator`, which makes it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/termination/policy.py`
- `src/substrate/termination/terminator.py`, `consult`
- `tests/predicate/test_predicate.py`, which makes a `TermContext` by field names

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A policy reads the same six fields and cannot change them.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/termination/policy.py`

### Edits

**`src/substrate/termination/policy.py`**, lines 7–12. Old:

```python
import enum
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from ..event import Event
```

New:

```python
import enum
from collections.abc import Callable
from typing import Any

from msgspec import Struct

from ..event import Event
```

**`src/substrate/termination/policy.py`**, lines 22–23. Old:

```python
@dataclass(frozen=True)
class TermContext:
```

New:

```python
class TermContext(Struct, frozen=True):
```

### Content assertions

- `grep -q "class TermContext(Struct, frozen=True):" src/substrate/termination/policy.py`
- `sh -c '! grep -n "dataclass" src/substrate/termination/policy.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/termination/policy.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/termination/policy.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/termination tests/predicate tests/topology tests/runtime tests/test_public_api.py tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- `substrate.TerminationMatched` and `substrate.RunFinalised` as before (`tests/termination/test_terminator.py`).

## rules

- 16: known fields make "a dataclass, or the project's own equivalent such as a msgspec `Struct`". The values stay frozen.
- 12: msgspec is already the library's form for such values: `Event`, `Budget`, `Logical`, every lifecycle event.

## done criteria

Making the context takes no call of `object.__setattr__` for each field.

## notes

`CHUNKS.md` does not name this place; it was found by measuring. `consult` takes 0.82 µs, against 0.52 in pass 2. Card 305 takes away about 0.17. The rest of the difference is the reading of `running`, `started`, `ended` and `phase` through the Bus's properties, which is what keeps the `Terminator` out of the Bus's private fields. Making the frozen dataclass takes 338 ns and the Struct 42, so the card gives back more than the properties cost.

In both repositories only `Terminator.consult` and `tests/predicate/test_predicate.py` make a `TermContext`, both by field names, and nothing calls a function of `dataclasses` on one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
