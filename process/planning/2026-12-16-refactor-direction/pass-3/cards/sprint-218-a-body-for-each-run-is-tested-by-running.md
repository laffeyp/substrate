---
id: 218
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 218 — one body for each run is tested by running

## scope

`tests/topology/test_declaration_state_shared.py` runs a Topology whose Producer has a `state` factory and reads from the record that its firings share one body in a run and that each run gets a new one. It makes no `Registration`.

## prerequisites

- 148 (gives the Topology its `run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `src/substrate/producer/producer.py`
- `tests/topology/test_declaration_state_shared.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_declaration_state_shared.py`

### Edits

**`tests/topology/test_declaration_state_shared.py`**, lines 5–56, the rest of the file. Old:

```python
from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

import msgspec

from substrate.producer import definition as _prod
from substrate.topology import definition as _topo


class decl:
    Body = _prod.Body
    Producer = _prod.Producer
    Topology = _topo.Topology
    Initial = _topo.Initial


class _Tick(msgspec.Struct, frozen=True):
    n: int


def _stateful_body_factory() -> decl.Body[Any, _Tick]:
    seen: list[int] = []

    async def body(_input: Any) -> AsyncIterator[_Tick]:
        seen.append(len(seen))
        yield _Tick(n=len(seen))

    body._seen = seen  # type: ignore[attr-defined]
    return body


def _registered_tick_factory() -> Any:
    p = decl.Producer(body=_stateful_body_factory(), emits=(_Tick,), state=_stateful_body_factory)
    topo = decl.Topology(producers=(p,), initial=(decl.Initial(p, None),))
    reg = topo.to_registration()
    (only,) = reg.producer_kinds.values()
    return only.factory


def test_state_body_is_shared_across_firings_within_one_run() -> None:
    factory = _registered_tick_factory()
    first = factory()
    second = factory()
    assert first is second, "state= body must be shared across firings within a run"


def test_state_body_is_fresh_across_runs() -> None:
    first_run = _registered_tick_factory()()
    second_run = _registered_tick_factory()()
    assert first_run is not second_run, "state= body must be fresh per run"
```

New:

```python
from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

from msgspec import Struct

from substrate.producer.producer import Body, Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Tick(Struct, frozen=True):
    n: int


def _counting_body() -> Body[None, Tick]:
    fired = 0

    async def count_firings(_input: None) -> AsyncIterator[Tick]:
        nonlocal fired
        fired += 1
        yield Tick(n=fired)

    return count_firings


_COUNTER = Producer(_counting_body(), (Tick,), state=_counting_body)
_FIRED_TWICE = Topology(
    producers=(_COUNTER,), initial=(Initial(_COUNTER, None), Initial(_COUNTER, None))
)


async def _ticks_of_a_run(root: Path) -> list[int]:
    await _FIRED_TWICE.run(root)
    return [frame["payload"]["n"] for frame in read_record(root) if frame["kind"] == "Tick"]


async def test_state_body_is_shared_across_firings_within_one_run(tmp_path: Path) -> None:
    assert await _ticks_of_a_run(tmp_path) == [1, 2]


async def test_state_body_is_fresh_across_runs(tmp_path: Path) -> None:
    first = await _ticks_of_a_run(tmp_path / "first")
    second = await _ticks_of_a_run(tmp_path / "second")

    assert first == second == [1, 2]
```

### Content assertions

- `sh -c '! grep -n "to_registration" tests/topology/test_declaration_state_shared.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_declaration_state_shared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_declaration_state_shared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 15: the count a body keeps is its own variable, not an attribute set on a function.
- 21: the tests run a Topology and read its record, so how a run keeps its bodies can change.

## done criteria

The rule of one body for each run is tested without a `Registration`.

## notes

`tests/topology/test_to_registration.py` tests `to_registration()` itself, so it stays while the method does and goes with it in card 244.

A body ends its one step before the next firing's begins, or not; either way the first to add to the count writes 1 and the second 2, and the Bus appends them in the order they are yielded.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
