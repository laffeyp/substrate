---
id: 323
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 323 — two tests of the Topology say what they take

## scope

No function in `tests/topology/test_describe.py` or `test_validate.py` takes or returns `Any`, and the first takes `Producer` and `Topology` from their own modules.

## prerequisites

- 321, 322 (mend the rest of the folder, which this card's checks read whole)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/topology/test_describe.py`
- `tests/topology/test_validate.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every test and every assertion stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_describe.py`
- `tests/topology/test_validate.py`

### Edits

**`tests/topology/test_describe.py`**. Old:

```python
from substrate.producer.definition import Producer
from substrate.producer.embedded import Embedded
from substrate.route import Route, Slot
from substrate.topology.definition import Initial, Topology
```

New:

```python
from substrate.producer.embedded import Embedded
from substrate.producer.producer import Body, Producer
from substrate.route import Route, Slot
from substrate.topology.topology import Initial, Topology
```

Old:

```python
    def make_body() -> Any:
```

New:

```python
    def make_body() -> Body[Ping, Pong]:
```

**`tests/topology/test_validate.py`**. Old:

```python
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any

import pytest
```

New:

```python
from collections.abc import AsyncIterator
from dataclasses import dataclass, replace
from enum import StrEnum

import pytest
```

Old:

```python
from substrate.producer.producer import Producer
```

New:

```python
from substrate.producer.producer import Body, Producer
```

Old:

```python
async def writer(_input: Any) -> Any:
    yield Draft(words=1)


_WRITER = Producer(writer, (Draft,))


def _topology(producer: Any = _WRITER, **declared: Any) -> Topology:
```

New:

```python
async def writer(_input: None, /) -> AsyncIterator[Draft]:
    yield Draft(words=1)


_WRITER = Producer(writer, (Draft,))


def _topology(
    producer: Producer[None, Draft] = _WRITER, **declared: tuple[object, ...]
) -> Topology:
```

Old:

```python
def test_a_part_may_listen_to_an_event_the_run_emits(listeners: Any) -> None:
```

New:

```python
def test_a_part_may_listen_to_an_event_the_run_emits(
    listeners: dict[str, tuple[object, ...]],
) -> None:
```

Old:

```python
    def make() -> Any:
        async def body(_input: Any) -> Any:
            yield Draft(words=1)
```

New:

```python
    def make() -> Body[None, Draft]:
        async def body(_input: None, /) -> AsyncIterator[Draft]:
            yield Draft(words=1)
```

Old:

```python
    def broken() -> Any:
```

New:

```python
    def broken() -> Body[None, Draft]:
```

Old:

```python
def test_a_wall_clock_cooldown_is_found_on_the_trigger_and_on_its_policy(declared: Any) -> None:
```

New:

```python
def test_a_wall_clock_cooldown_is_found_on_the_trigger_and_on_its_policy(
    declared: dict[str, WallClock | WhileTrue],
) -> None:
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/topology/test_describe.py tests/topology/test_validate.py`.

### Content assertions

- `sh -c '! grep -n "\bAny\b" tests/topology/test_validate.py'`
- `sh -c '! grep -rnE "\.definition import|runtime\.execution" tests/topology'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select F401,F841,FBT001,SLF001,ANN401,PT011,PLC0415,E402 tests/topology/test_describe.py tests/topology/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_describe.py tests/topology/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_describe.py tests/topology/test_validate.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 16: a body is a `Body`, and what a test is given has a type.

## done criteria

`ANN401` finds nothing in `tests/topology/`.

## notes

`Embedded[Any, Any]` in `test_describe.py` stays, and so does its import of `Any`: the class takes two types that the embedding does not know, and `ANN401` asks only of what a function takes or gives.

`_DeafProjection` in `test_validate.py` and `_Part` in `tests/bus/test_dispatch.py` carry `@dataclass`. No card adds one, and the ones that stand go after pass 6.

The other seven files of the folder were read and break no rule: `test_composition.py`, `test_declaration_state_shared.py`, `test_joins.py`, `test_run.py`, `test_run_start.py`, `test_runtime.py`, and `test_at_rest.py`, which card 005 writes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
