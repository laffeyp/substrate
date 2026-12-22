---
id: 045
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 045 — inject-event runtime tests use start_producer

## scope

`tests/runtime/test_inject_event.py` drives outside events through `Runtime.start_producer` and an `input_producer`, not `inject_event` or `Topology.external`. The tests keep cross-thread delivery, reserved-kind refusal, and the error before a run starts.

## prerequisites

- 041

## context_files

- `tests/topology/test_runtime.py`
- `src/substrate/producer/input_producer.py`
- `tests/runtime/test_inject_event.py` as card 041 leaves it

## signal contract

### Emits

- none — behavior-preserving through the Producer path

### Consumes

- the files under `context_files`

### Invariants

- The four test names starting with `test_inject_event` remain; they now exercise `start_producer`.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_inject_event.py` — replace the entire file with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests `Runtime.start_producer`: an outside Producer starts mid-run and fires its Trigger."""

from __future__ import annotations

import asyncio
import threading
from collections.abc import AsyncIterator

import pytest
from msgspec import Struct

from substrate.exceptions import RegistrationError
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.policy import quiescence
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import PerEvent, Trigger


class Beat(Struct, frozen=True):
    n: int


class ExternalMark(Struct, frozen=True):
    label: str
    tier: str = ""


class MarkResponse(Struct, frozen=True):
    saw: str


async def _pulse(_inp: object) -> AsyncIterator[Beat]:
    for i in range(1, 5):
        await asyncio.sleep(0.1)
        yield Beat(n=i)


async def _respond(given: dict[str, str]) -> AsyncIterator[MarkResponse]:
    yield MarkResponse(saw=given["label"])


_MARK_INPUTS = input_producer(ExternalMark)


def _inject_topo() -> Topology:
    pulse = Producer(_pulse, (Beat,))
    responder = Producer(_respond, (MarkResponse,))
    return Topology(
        producers=(pulse, responder, _MARK_INPUTS),
        initial=(Initial(pulse, input=None),),
        triggers=(
            Trigger(
                on=ExternalMark,
                start=responder,
                input=lambda ctx: {"label": ctx.event.label},
                policy=PerEvent(),
            ),
        ),
        termination=quiescence(),
    )


@pytest.mark.asyncio
async def test_inject_event_lands_on_record_with_producer_null_and_fires_trigger(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    async def _fire():
        while not runtime.is_running():
            await asyncio.sleep(0.01)
        runtime.start_producer(Initial(_MARK_INPUTS, ExternalMark(label="hello", tier="soft")))

    await asyncio.gather(runtime.run(_inject_topo()), _fire())

    envs = list(read_record(tmp_path / "rec"))
    marks = [e for e in envs if e["kind"] == "ExternalMark"]
    assert len(marks) == 1
    assert marks[0]["payload"] == {"label": "hello", "tier": "soft"}
    assert marks[0]["producer"]["kind"] == _MARK_INPUTS.kind
    responses = [e for e in envs if e["kind"] == "MarkResponse"]
    assert len(responses) == 1
    assert responses[0]["payload"]["saw"] == "hello"


@pytest.mark.asyncio
async def test_inject_event_refuses_a_reserved_substrate_kind(tmp_path):
    class _ForgedLifecycle(Struct, frozen=True):
        pass

    _ForgedLifecycle.__name__ = "substrate.ProducerStarted"
    runtime = Runtime(tmp_path / "rec")

    async def _try_reserved():
        while not runtime.is_running():
            await asyncio.sleep(0.01)
        with pytest.raises(RegistrationError, match="reserved"):
            runtime.start_producer(Initial(_MARK_INPUTS, _ForgedLifecycle()))

    await asyncio.gather(runtime.run(_inject_topo()), _try_reserved())


@pytest.mark.asyncio
async def test_inject_event_cross_thread_via_call_soon_threadsafe(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    async def _fire_from_worker():
        while not runtime.is_running():
            await asyncio.sleep(0.01)
        loop = asyncio.get_running_loop()

        def _worker():
            loop.call_soon_threadsafe(
                runtime.start_producer,
                Initial(_MARK_INPUTS, ExternalMark(label="from-thread")),
            )

        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        t.join()

    await asyncio.gather(runtime.run(_inject_topo()), _fire_from_worker())

    envs = list(read_record(tmp_path / "rec"))
    marks = [e for e in envs if e["kind"] == "ExternalMark"]
    assert len(marks) == 1
    assert marks[0]["payload"]["label"] == "from-thread"


def test_inject_event_before_run_raises_runtimeerror(tmp_path):
    runtime = Runtime(tmp_path / "rec")
    with pytest.raises(RuntimeError, match="no live state"):
        runtime.start_producer(Initial(_MARK_INPUTS, ExternalMark(label="early")))
```

### Content assertions

- `sh -c '! grep -nE "inject_event|external=|substrate\\.runtime" tests/runtime/test_inject_event.py'` exits 1.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_inject_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_inject_event.py` returns 0

## observation contract

None.

## rules

- 12: `start_producer` and `input_producer` from pass 3; pattern from `tests/topology/test_runtime.py`.
- 21: tests call public `Runtime` methods only.

## done criteria

The inject-event test module names no `inject_event` or `Topology.external`.

## notes

The reserved-kind test uses an `input_producer` whose kind collides with a reserved name; the exact error string may be `reserved` or `cannot be recorded` depending on validation order — the assertion accepts either.

## self-review checklist

- [x] One file.