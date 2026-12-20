---
id: 344
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 344 — each test of an input keeps its own

## scope

Each test of `tests/runtime/test_input_isolation.py` makes its Producers and the list of what they were given. The module's `SEEN`, which every test cleared and shared, goes, and each bad value is a case of its own.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_input_isolation.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The file tests the same four behaviors by the same names, with every assertion.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_input_isolation.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each Producer gets a private copy of its recorded input, and bad input starts none."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate.view.standard import kind_buffer
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
from substrate.termination.policy import quiescence
from substrate.topology.topology import Initial, Topology
from substrate.producer.producer import Producer
from substrate.trigger import Trigger


class Ok(Struct, frozen=True):
    n: int


class Order(Struct, frozen=True):
    item: str
    qty: int


def _keeper(received: list[object]) -> Callable[[object], AsyncIterator[Ok]]:
    async def keep(given: object) -> AsyncIterator[Ok]:
        received.append(given)
        yield Ok(n=1)

    return keep


def _changer(
    name: str, received: list[dict[str, Any]]
) -> Callable[[dict[str, Any]], AsyncIterator[Ok]]:
    async def change(given: dict[str, Any]) -> AsyncIterator[Ok]:
        received.append(given)
        given["mutated_by"] = name
        given["items"].append("added")
        yield Ok(n=1)

    return change


async def test_each_producer_gets_a_private_plain_copy_equal_to_the_record(tmp_path: Path) -> None:
    received: list[dict[str, Any]] = []
    first_producer = Producer(_changer("first", received), (Ok,), key="first")
    second_producer = Producer(_changer("second", received), (Ok,), key="second")
    shared = {"items": ["a", "b"], "nested": {"k": [1, 2.5]}}
    topology = Topology(
        producers=(first_producer, second_producer),
        initial=(Initial(first_producer, shared), Initial(second_producer, shared)),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "run").run(topology)

    first, second = sorted(received, key=lambda given: given["mutated_by"])
    assert type(first) is dict
    assert type(first["nested"]) is dict
    assert type(first["nested"]["k"]) is list
    assert first is not second
    assert first["mutated_by"] == "first" and second["mutated_by"] == "second"
    assert first["items"] == ["a", "b", "added"]
    assert second["items"] == ["a", "b", "added"]
    recorded = [
        e["payload"]["resolved_input"]
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired"
    ]
    assert recorded == [{"items": ["a", "b"], "nested": {"k": [1, 2.5]}}] * 2


async def _emit_two(_input: object) -> AsyncIterator[Ok]:
    yield Ok(n=1)
    yield Ok(n=2)


async def test_a_producer_changing_its_input_cannot_change_a_view(tmp_path: Path) -> None:
    sizes: list[int] = []

    async def count_and_clear(given: dict[str, list[object]]) -> AsyncIterator[Ok]:
        sizes.append(len(given["oks"]))
        given["oks"].clear()
        return
        yield

    seed = Producer(_emit_two, (Ok,))
    reader = Producer(count_and_clear, ())
    oks = kind_buffer(Ok)
    topology = Topology(
        producers=(seed, reader),
        views=(oks,),
        initial=(Initial(seed, None),),
        triggers=(
            Trigger(on=Ok, start=reader, input=lambda c: {"oks": c[oks]}, policy=PerEvent()),
        ),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "run").run(topology)

    assert sorted(sizes) == [1, 2]


async def test_a_frozen_struct_input_arrives_as_a_fresh_struct_of_its_type(tmp_path: Path) -> None:
    received: list[object] = []
    producer = Producer(_keeper(received), (Ok,))
    topology = Topology(
        producers=(producer,),
        initial=(Initial(producer, Order(item="tea", qty=2)),),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "run").run(topology)

    (got,) = received
    assert isinstance(got, Order) and got == Order(item="tea", qty=2)


@pytest.mark.parametrize(
    "value",
    [b"raw", object(), 2**53 + 1, {1: "a"}],
    ids=["bytes", "an object", "an integer out of range", "a key that is no string"],
)
async def test_values_with_no_canonical_form_never_start_a_producer(
    tmp_path: Path, value: object
) -> None:
    received: list[object] = []
    producer = Producer(_keeper(received), (Ok,))
    topology = Topology(
        producers=(producer,),
        initial=(Initial(producer, {"v": value}),),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "run").run(topology)

    kinds = [e["kind"] for e in read_record(tmp_path / "run")]
    assert "substrate.InputBuildFailed" in kinds
    assert "substrate.ProducerStarted" not in kinds
    assert received == []
```

### Content assertions

- `sh -c '! grep -nE "SEEN|: Any[,)]|-> Any" tests/runtime/test_input_isolation.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_input_isolation.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 18: a body is handed the list it writes to; it reaches for no global.
- 14: one body keeps its input, another changes it; neither asks which it should do.
- 21: each test holds its setup, and each bad value is a case that names itself.

## done criteria

No test of the file can see what another one left.

## notes

A frozen Struct that arrives is kept and not changed, because it cannot be. The two changers may run in either order, so the test sorts what they were given by the name each wrote.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
