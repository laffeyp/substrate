---
id: 319
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 319 — a body is tested by the events it gives

## scope

`tests/producer/test_on_failure.py` and `test_producer_runs_from_declaration.py` read a body's events in an async test, import at their top, and hold no `Any` and no part that no test uses.

## prerequisites

- 318 (mends the last findings of the folder but these)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/producer/test_on_failure.py`
- `tests/producer/test_producer_runs_from_declaration.py`
- `src/substrate/producer/error_to_event.py`
- `src/substrate/producer/definition.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The eight tests stay, with every assertion.

## artifact contract

### Files created

- none

### Files modified

- `tests/producer/test_on_failure.py`
- `tests/producer/test_producer_runs_from_declaration.py`

### Edits

**`tests/producer/test_on_failure.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `on_failure` turns a raise in a Producer body into the event its `emit` builds."""

import asyncio
import inspect

import pytest

from substrate.producer.error_to_event import on_failure


def _describe(given, error):
    return ("failed", given, type(error).__name__)


async def _raise_at_once(_given):
    raise KeyError("k")
    yield


async def _raise_after_one(_given):
    yield "before"
    raise ValueError("late")


async def _succeed(_given):
    yield "a"
    yield "b"


async def _be_cancelled(_given):
    raise asyncio.CancelledError
    yield


async def _events(body, given):
    return [event async for event in on_failure(body, emit=_describe)(given)]


async def test_a_raise_becomes_the_event_built_from_the_input_and_the_error():
    assert await _events(_raise_at_once, {"n": 1}) == [("failed", {"n": 1}, "KeyError")]


async def test_a_body_that_succeeds_passes_through_unchanged():
    assert await _events(_succeed, 0) == ["a", "b"]


async def test_events_given_before_the_raise_are_kept_and_the_failure_follows():
    assert await _events(_raise_after_one, 7) == ["before", ("failed", 7, "ValueError")]


def test_the_wrapped_body_is_still_an_async_generator_function():
    assert inspect.isasyncgenfunction(on_failure(_succeed, emit=_describe))


async def test_a_cancellation_is_passed_on():
    with pytest.raises(asyncio.CancelledError):
        await _events(_be_cancelled, 0)
```

**`tests/producer/test_producer_runs_from_declaration.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a declared Producer runs and that the run manifest names its own body."""

import json

import pytest
from msgspec import Struct

from substrate.event.kinds import RUN_STARTED
from substrate.producer.definition import ProducerFactory
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Tick(Struct, frozen=True):
    n: int


async def _ticker(_input):
    for n in (1, 2):
        yield Tick(n=n)


@pytest.fixture
async def frames(tmp_path):
    ticker = Producer(_ticker, (Tick,))
    await Topology(producers=(ticker,), initial=(Initial(ticker, None),)).run(tmp_path)
    return list(read_record(tmp_path))


def test_the_old_name_of_a_factory_of_bodies_is_public():
    def make() -> object:
        return _ticker

    factory: ProducerFactory = make

    assert factory() is _ticker


async def test_a_declared_producer_records_the_events_of_its_body(frames):
    assert [frame["payload"]["n"] for frame in frames if frame["kind"] == "Tick"] == [1, 2]


async def test_the_manifest_names_the_body_itself(frames):
    (started,) = [frame["payload"] for frame in frames if frame["kind"] == RUN_STARTED]
    described = json.dumps(started, default=str)

    assert "_ticker" in described
    assert "_factory" not in described
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/producer/test_on_failure.py tests/producer/test_producer_runs_from_declaration.py`.

### Content assertions

- `sh -c 'test "$(cat tests/producer/test_on_failure.py tests/producer/test_producer_runs_from_declaration.py | grep -cE "^(async )?def test_")" -eq 8'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/producer` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,E722,BLE001,S110,PT011 tests/producer` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/producer/test_on_failure.py tests/producer/test_producer_runs_from_declaration.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_on_failure.py tests/producer/test_producer_runs_from_declaration.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: the imports are at the top.
- 11: `Mark` and `_marker` were used by no test.
- 12: `asyncio_mode = "auto"` runs an async test, where each called `asyncio.run` itself. The run two tests need is one fixture.
- 16: the events are compared by value, so no `Any` is needed.

## done criteria

No code of the standard finds anything in `tests/producer/`.

## notes

`ProducerFactory` is a name of the deprecated `producer/definition.py`, and its test goes with it in pass 6.

The other five files of the folder were read and break no rule: `test_exceptions.py`, `test_input_producer.py`, `test_start.py` and `test_topology_producer.py`, and `test_composition.py` as card 318 leaves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
