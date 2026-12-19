---
id: 304
status: pending
phase: 3
pass_kind: functional
---

# Sprint 304 — a Route and its Slot work out their names once

## scope

`Slot.wire_name`, `Route.event_types` and `Route.id` are worked out once, on first use. Today the Bus works all three out again for each event a Route stages. Their values do not change.

## prerequisites

- 066, 077 (write `route/route.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/route/route.py`
- `src/substrate/bus/open_bus.py`, `_stage_routes`
- `tests/route/test_routes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A Route's `id` and a Slot's `wire_name` are the same text as before, and a Route or Slot made by `dataclasses.replace` works out its own.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/route/route.py`

### Edits

**`src/substrate/route/route.py`**, lines 7–9. Old:

```python
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType
```

New:

```python
from collections.abc import Callable
from dataclasses import dataclass
from functools import cached_property
from typing import Any, NewType
```

**`src/substrate/route/route.py`**, lines 25–26. Old:

```python
    @property
    def wire_name(self) -> str:
```

New:

```python
    @cached_property
    def wire_name(self) -> str:
```

**`src/substrate/route/route.py`**, lines 42–43. Old:

```python
    @property
    def event_types(self) -> tuple[type[Any], ...]:
```

New:

```python
    @cached_property
    def event_types(self) -> tuple[type[Any], ...]:
```

**`src/substrate/route/route.py`**, lines 50–51. Old:

```python
    @property
    def id(self) -> RouteId:
```

New:

```python
    @cached_property
    def id(self) -> RouteId:
```

### Content assertions

- `sh -c 'test "$(grep -c "@cached_property" src/substrate/route/route.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/route tests/bus tests/topology tests/trigger tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- `substrate.InjectionApplied` with `target_input_slot` `last_n` for a Slot of that name (`tests/route/test_routes.py`).

## rules

- 12: `functools.cached_property` of the standard library, as in cards 302 and 303.
- 16: the names are worked out from the fields of a frozen part, not declared beside them.

## done criteria

A Route that stages a thousand events builds its id once.

## notes

`CHUNKS.md` does not name this place. It was found by reading: pass 2's `RouteReg` held `id` and `slot`, filled once. On the machine of this deck `Route.id` takes 0.74 µs to work out and an unnamed Slot's `wire_name` 0.31 µs.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
