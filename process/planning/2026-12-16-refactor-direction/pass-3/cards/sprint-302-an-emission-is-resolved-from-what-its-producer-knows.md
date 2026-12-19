---
id: 302
status: pending
phase: 3
pass_kind: functional
---

# Sprint 302 — an emission is resolved from what its Producer works out once

## scope

Resolving an emission builds no table and no dataclass. `Producer` works out its `kind` and its event types by kind once, on first use, and `_declared_version` reads them. `Emission`, `ExternalEmission` and `ResolvedEvent`, made anew for each event, are frozen msgspec Structs. What an emission resolves to does not change.

## prerequisites

- 061, 063, 069 (write `producer/producer.py`)
- 127 (creates `bus/resolution.py` and its test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/producer.py`
- `src/substrate/bus/resolution.py`
- `tests/bus/test_resolution.py`
- `src/substrate/runtime/external_event.py`, lines 98–150, which makes a `ResolvedEvent` and an `ExternalEmission` by name

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A Producer's `kind` is the same text as before, and a Producer made by `dataclasses.replace` works out its own.
- Two Producers are equal when their fields are equal, whether or not either has been asked for its kind.
- An undeclared, reserved or ill-typed emission is recorded as `substrate.ProducerEmittedInvalidEvent` with the same reason.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/producer.py`
- `src/substrate/bus/resolution.py`

### Edits

**`src/substrate/producer/producer.py`**, lines 7–10. Old:

```python
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import NewType, Protocol
```

New:

```python
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from functools import cached_property
from typing import NewType, Protocol
```

**`src/substrate/producer/producer.py`**, lines 46–47. Old:

```python
    @property
    def kind(self) -> ProducerKind:
```

New:

```python
    @cached_property
    def kind(self) -> ProducerKind:
```

**`src/substrate/producer/producer.py`**, lines 57–58. Old:

```python
    @property
    def export_map(self) -> dict[str, str] | None:
```

New:

```python
    @cached_property
    def types_by_kind(self) -> Mapping[str, type[Out]]:
        return {event_type.__name__: event_type for event_type in self.emits}

    @property
    def export_map(self) -> dict[str, str] | None:
```

**`src/substrate/bus/resolution.py`**, lines 7–9. Old:

```python
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any
```

New:

```python
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any
```

**`src/substrate/bus/resolution.py`**, lines 24–38. Old:

```python
@dataclass(frozen=True)
class Emission:
    producer: ProducerRef
    emitted: object


@dataclass(frozen=True)
class ExternalEmission:
    kind: str
    canonical: SafeCanonical


@dataclass(frozen=True)
class ResolvedEvent:
    kind: str
```

New:

```python
class Emission(Struct, frozen=True):
    producer: ProducerRef
    emitted: object


class ExternalEmission(Struct, frozen=True):
    kind: str
    canonical: SafeCanonical


class ResolvedEvent(Struct, frozen=True):
    kind: str
```

**`src/substrate/bus/resolution.py`**, line 125. Old:

```python
    declared = {event_type.__name__: event_type for event_type in producer.emits}.get(kind)
```

New:

```python
    declared = producer.types_by_kind.get(kind)
```

**`src/substrate/bus/resolution.py`**, line 138. Old:

```python
    return replace(resolved, recorded_payload=_recorded_payload(record, canonical))
```

New:

```python
    return msgspec.structs.replace(resolved, recorded_payload=_recorded_payload(record, canonical))
```

### Content assertions

- `sh -c 'test "$(grep -c "@cached_property" src/substrate/producer/producer.py)" -eq 2'`
- `sh -c '! grep -nE "dataclass|producer\.emits" src/substrate/bus/resolution.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/producer.py src/substrate/bus/resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/producer.py src/substrate/bus/resolution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/producer tests/topology tests/runtime/test_external_event.py tests/runtime/test_append_at_rest.py tests/runtime/test_inject_event.py tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- `Draft@4` for a declared event of schema version 4, and `substrate.ProducerEmittedInvalidEvent` with `unknown_kind`, `schema_violation` and `non_canonical_value` for the five bad ones (`tests/bus/test_resolution.py`).

## rules

- 11: what a Producer may emit is asked of the Producer; the Bus no longer builds the answer from its fields.
- 12: `functools.cached_property` of the standard library keeps a value worked out once; `msgspec.structs.replace` is the one `bus/open_bus.py` uses.
- 16: the kind and the table are worked out from the fields, not declared beside them, and a frozen Producer cannot leave them stale. The three messages are Structs, as the lifecycle events are that share the Bus's queue with them.

## done criteria

A second emission of one Producer reads a table that the first one made.

## notes

Pass 2 built the table once, in the `Registration`, when the run opened. `cached_property` writes into the instance's `__dict__`, so it works on a frozen dataclass, and `dataclasses` leaves it out of `==`, `hash`, `repr` and `replace`. A small file typed for the purpose, with a frozen dataclass and a subclass of it, passes `mypy --strict` and shows all four.

`Producer.kind` ran a regular expression each time it was read, 0.3 µs. A Trigger reads it at each firing and `completed` at each end of a Producer.

A frozen Struct of five fields takes 41 ns to make, against 265 ns for the frozen dataclass; one of two fields 29 against 113.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
