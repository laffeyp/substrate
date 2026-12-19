---
id: 218
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 218 — one body for each run is tested by running

## scope

`tests/topology/test_declaration_state_shared.py` runs a Topology whose Producer has a `state` factory and reads from the record that its firings share one body in a run and that each run gets a new one. `tests/topology/test_to_registration.py`, which tests the method that goes, is removed; the notes give the place of each of its cases.

## prerequisites

- 132 (gives the Topology `bodies_for_run` and adds `tests/topology/test_validate.py`)
- 148 (gives the Topology its `run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `src/substrate/producer/producer.py`
- `tests/topology/test_declaration_state_shared.py`
- `tests/topology/test_to_registration.py`
- `tests/topology/test_describe.py`
- `tests/topology/test_validate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each case of the removed file is a case of a file that stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_declaration_state_shared.py`

### Files removed

- `tests/topology/test_to_registration.py`

### Edits

`git rm tests/topology/test_to_registration.py`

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

- `sh -c '! git grep -n "to_registration" -- tests/topology/test_declaration_state_shared.py'`
- `test ! -e tests/topology/test_to_registration.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_declaration_state_shared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_declaration_state_shared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 12: two files tested one rule, and one of them is kept.
- 15: the count a body keeps is its own variable, not an attribute set on a function.
- 21: the tests run a Topology and read its record, so how a run keeps its bodies can change.

## done criteria

The rule of one body for each run is tested without a `Registration`.

## notes

The removed file is named for `to_registration()`, which card 244 removes (C12). Its cases and their places:

| Case of the removed file | Place |
| --- | --- |
| `test_stateful_factory_hands_back_one_body_per_run`: one body within a run | `test_state_body_is_shared_across_firings_within_one_run` |
| the same test: another body for another run | `test_state_body_is_fresh_across_runs`, and `test_each_run_gets_its_own_body_of_a_producer_with_state` in `tests/topology/test_validate.py` |
| `test_embedded_registration_carries_the_export_map` | `test_an_embedded_topology_is_described_with_its_exports` in `tests/topology/test_describe.py`, and `test_producer_kind_reads_the_export_map_from_the_declaration_not_a_built_factory` in `tests/producer/test_composition.py` |

A body ends its one step before the next firing's begins, or not; either way the first to add to the count writes 1 and the second 2, and the Bus appends them in the order they are yielded.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
