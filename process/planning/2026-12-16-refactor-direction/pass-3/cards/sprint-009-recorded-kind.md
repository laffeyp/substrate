---
id: 009
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 009 — one function gives the kind an event type is recorded under

## scope

`event/kinds.py` gains `recorded_kind(event_type)`: the `wire_kind` a type declares, or its class name when it declares none. A new test file, `tests/event/test_kinds.py`, covers it.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/event/kinds.py`
- `src/substrate/event/lifecycle.py`
- `src/substrate/topology/definition.py`, lines 173–175
- `src/substrate/producer/embedded.py`, lines 43–44

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `event/kinds.py` imports nothing but `annotations`.

## artifact contract

### Files created

- `tests/event/test_kinds.py`

### Files modified

- `src/substrate/event/kinds.py`

### Edits

**`src/substrate/event/kinds.py`**, line 3. Old:

```python
"""The reserved lifecycle kinds, the prefix that reserves them, and their two versions."""
```

New:

```python
"""The kind an event type is recorded under, and the reserved lifecycle kinds and versions."""
```

**`src/substrate/event/kinds.py`**, lines 46–47, the end of the file. Old:

```python
def lifecycle_schema(kind: str) -> str:
    return f"{kind}@{LIFECYCLE_SCHEMA_VERSION}"
```

New:

```python
def lifecycle_schema(kind: str) -> str:
    return f"{kind}@{LIFECYCLE_SCHEMA_VERSION}"


def recorded_kind(event_type: type) -> str:
    declared = getattr(event_type, "wire_kind", None)
    return declared if isinstance(declared, str) else event_type.__name__
```

**`tests/event/test_kinds.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the kind an event type is recorded under."""

from msgspec import Struct

from substrate.event.kinds import PRODUCER_COMPLETED, recorded_kind
from substrate.event.lifecycle import ProducerCompleted


class CountReached(Struct, frozen=True):
    n: int


class CableLaid(Struct, frozen=True):
    wire_kind: str


def test_a_lifecycle_event_is_recorded_under_its_reserved_kind():
    assert recorded_kind(ProducerCompleted) == PRODUCER_COMPLETED


def test_an_application_event_is_recorded_under_its_class_name():
    assert recorded_kind(CountReached) == "CountReached"


def test_a_field_named_wire_kind_does_not_name_the_kind():
    assert recorded_kind(CableLaid) == "CableLaid"
```

### Content assertions

- `grep -q "^def recorded_kind(event_type: type) -> str:$" src/substrate/event/kinds.py`
- `test -s tests/event/test_kinds.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/kinds.py tests/event/test_kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/kinds.py tests/event/test_kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/test_structure.py` returns 0

## observation contract

None; no code calls the function until card 010.

## rules

- 11: what kind a type is recorded under is knowledge about kinds, and the module of the kinds holds it.
- 12: the body is the one `_wire_kind` has today; card 010 removes that copy and the other.
- 17: the name says what the function gives; the plan's words are "the kind an event type is recorded under".
- 21: each test names one behavior and calls the function.

## done criteria

`recorded_kind` exists in `event/kinds.py` and its three cases are tested.

## notes

`FORM-substrate.md` puts `is_reserved` in this module by rule 11, "one module holds it"; the same ground holds here. Of the two copies, `_wire_kind` is the right one: for a Struct with a field named `wire_kind`, `_inner_kind` gives the text of the field's descriptor. No event type in either repository has such a field.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
