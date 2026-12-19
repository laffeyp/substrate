---
id: 150
status: pending
phase: 3
pass_kind: functional
---

# Sprint 150 — a Topology runs inside a Producer

## scope

`producer/topology_producer.py` is created. `topology_producer(topology, exports, record_root=...)` gives a Producer whose body runs that Topology into a record of its own and yields each inner event that an `Export` names, as its outer event. `tests/producer/test_topology_producer.py` covers the exports, the inner record and a failed inner run.

## prerequisites

- 062, 063 (rename the error and give a Producer its `export_map`)
- 126 (creates `bus/phase.py`)
- 148 (gives the Topology its `run`)
- 149 (adds a line to the form's tree)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `EmbeddedSubstrate`
- `docs/specs/kernel_spec/v17.md`, "Substrate composes with itself"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/producer/embedded.py`
- `src/substrate/producer/producer.py`
- `src/substrate/producer/exceptions.py`
- `src/substrate/record/live.py`
- `src/substrate/topology/topology.py`

## signal contract

### Emits

- `substrate.ProducerFailed` with `inner_run_id` when the inner run fails, as `Embedded` does; no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- An inner event that no `Export` names never reaches the outer Bus.
- `Embedded` and `embedded_substrate` keep working.

## artifact contract

### Files created

- `src/substrate/producer/topology_producer.py`
- `tests/producer/test_topology_producer.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/producer/topology_producer.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`topology_producer`, a Producer that runs a Topology and yields the events it exports."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Iterator, Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any

import msgspec

from ..bus.phase import RunStatus
from ..event.kinds import recorded_kind
from ..record.live import LiveRecord
from .exceptions import EmbeddedRunFailedError
from .producer import Producer

if TYPE_CHECKING:
    from ..topology.run_result import RunResult
    from ..topology.topology import Topology

_POLL_S = 0.005


@dataclass(frozen=True)
class Export[Inner, Out]:
    inner: type[Inner]
    outer: type[Out]
    translate: Callable[[Inner], Out]


@dataclass(frozen=True, kw_only=True)
class TopologyProducer[In, Out](Producer[In, Out]):
    exports: tuple[Export[Any, Out], ...]

    @property
    def export_map(self) -> dict[str, str]:
        return {recorded_kind(export.inner): export.outer.__name__ for export in self.exports}


def topology_producer[In, Out](
    topology: Topology,
    exports: tuple[Export[Any, Out], ...],
    *,
    record_root: Callable[[In], Path | str],
    key: object = None,
    name: StrEnum | None = None,
    deterministic: bool = False,
) -> TopologyProducer[In, Out]:
    by_kind = {recorded_kind(export.inner): export for export in exports}

    async def inner_run(given: In) -> AsyncIterator[Out]:
        root = Path(record_root(given))
        inner_record = LiveRecord(root, resolve_blobs=True)
        run = asyncio.create_task(topology.run(root))
        try:
            is_over = False
            while not is_over:
                finished, _ = await asyncio.wait({run}, timeout=_POLL_S)
                is_over = bool(finished)
                for exported in _exported(by_kind, inner_record.read_new()):
                    yield exported
        finally:
            run.cancel()
            await asyncio.gather(run, return_exceptions=True)
        _refuse_failed_run(run.result())

    return TopologyProducer(
        body=inner_run,
        emits=tuple(dict.fromkeys(export.outer for export in exports)),
        key=key,
        name=name,
        deterministic=deterministic,
        exports=exports,
    )


def _exported[Out](
    by_kind: Mapping[str, Export[Any, Out]], frames: list[dict[str, Any]]
) -> Iterator[Out]:
    for frame in frames:
        export = by_kind.get(frame["kind"])
        if export is not None:
            yield export.translate(msgspec.convert(frame["payload"], export.inner))


def _refuse_failed_run(result: RunResult) -> None:
    if result.status == RunStatus.FAILED:
        raise EmbeddedRunFailedError(
            f"the inner run {result.run_id} failed",
            inner_run_id=result.run_id,
            inner_root=result.record_root,
        )
```

**`tests/producer/test_topology_producer.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a Topology inside a Producer: what crosses, the inner record, and an inner failure."""

from msgspec import Struct

from substrate.event.kinds import PRODUCER_FAILED, RUN_FINALISED, RUN_STARTED
from substrate.event.lifecycle import RunFinalised
from substrate.producer.producer import Producer
from substrate.producer.topology_producer import Export, topology_producer
from substrate.record.record_reader import read_record
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.topology.topology import Initial, Topology


class Tick(Struct, frozen=True):
    n: int


class Secret(Struct, frozen=True):
    n: int


class Counted(Struct, frozen=True):
    total: int


class Done(Struct, frozen=True):
    pass


async def tick(_input):
    for n in range(3):
        yield Tick(n=n)
        yield Secret(n=n)


_TICKER = Producer(tick, (Tick, Secret))
_CLOCK = Topology(producers=(_TICKER,), initial=(Initial(_TICKER, None),))
_STUCK = Topology(
    producers=(_TICKER,),
    initial=(Initial(_TICKER, None),),
    termination=TerminationPolicy("never", lambda context: Decision.CONTINUE),
)
_TICKS = Export(Tick, Counted, lambda tick: Counted(total=tick.n + 1))
_END = Export(RunFinalised, Done, lambda finalised: Done())


def _around(inner, *exports):
    producer = topology_producer(inner, exports, record_root=lambda given: given["root"])
    return producer, lambda root: Topology(
        producers=(producer,), initial=(Initial(producer, {"root": str(root)}),)
    )


async def _outer_frames(tmp_path, inner, *exports):
    _, outer = _around(inner, *exports)
    await outer(tmp_path / "inner").run(tmp_path / "outer")
    return list(read_record(tmp_path / "outer"))


async def test_only_exported_events_cross_each_as_its_outer_event(tmp_path):
    frames = await _outer_frames(tmp_path, _CLOCK, _TICKS, _END)

    crossed = [
        (frame["kind"], frame["payload"])
        for frame in frames
        if not frame["kind"].startswith("substrate.")
    ]
    assert crossed == [
        ("Counted", {"total": 1}),
        ("Counted", {"total": 2}),
        ("Counted", {"total": 3}),
        ("Done", {}),
    ]


async def test_the_inner_run_has_a_whole_record_of_its_own(tmp_path):
    outer = await _outer_frames(tmp_path, _CLOCK, _TICKS)

    inner = list(read_record(tmp_path / "inner"))
    assert inner[0]["kind"] == RUN_STARTED
    assert inner[-1]["kind"] == RUN_FINALISED
    assert inner[0]["payload"]["run_id"] != outer[0]["payload"]["run_id"]


async def test_a_failed_inner_run_fails_the_producer_and_names_the_run(tmp_path):
    frames = await _outer_frames(tmp_path, _STUCK, _TICKS)

    (failed,) = [frame["payload"] for frame in frames if frame["kind"] == PRODUCER_FAILED]
    inner_run_id = next(read_record(tmp_path / "inner"))["payload"]["run_id"]
    assert failed["inner_run_id"] == inner_run_id


def test_the_exports_are_described_by_kind():
    producer, outer = _around(_CLOCK, _TICKS, _END)

    topology = outer("/unused")

    assert producer.emits == (Counted, Done)
    assert producer.export_map == {"Tick": "Counted", RUN_FINALISED: "Done"}
    assert topology.manifest(topology.bodies_for_run()).exports == producer.export_map
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 129 leaves it. Old:

```
    supervisor.py
  event/
```

New:

```
    supervisor.py
    topology_producer.py
  event/
```

### Content assertions

- `test -s src/substrate/producer/topology_producer.py`
- `sh -c '! grep -nE "Runtime|inner_root_from|getattr" src/substrate/producer/topology_producer.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/topology_producer.py tests/producer/test_topology_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/topology_producer.py tests/producer/test_topology_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- In the outer record of the failed run: one `substrate.ProducerFailed` whose `inner_run_id` is the `run_id` of the inner `substrate.RunStarted`.
- In the inner record: a whole run, from `substrate.RunStarted` to `substrate.RunFinalised`.

## rules

- 11: the outer run knows a Producer and what it emits; that a Topology runs inside is the Producer's.
- 12: `Topology.run` runs it and `LiveRecord` follows its record.
- 16: what the Producer emits and its export map are worked out from the exports; an export is a type with three named fields, and its function is given the inner event, not a dict.
- 19: the inner run's own error is raised as it is; a run that failed is raised with its id.
- 20: the body owns the inner run and cancels it when it is cancelled itself.

## done criteria

A Topology is a Producer of another Topology, with its own record.

## notes

This is comment 13: "It probably just follows from the core substrate ideas." Kernel spec, "Substrate composes with itself": "A substrate instance is itself a Producer", with an export map from inner kind to outer schema.

**What replaces what.**

| Old | New |
| --- | --- |
| `Embedded.of(inner, emits, exports={Tick: Counted})` | `topology_producer(inner, (Export(Tick, Counted, ...),), record_root=...)` |
| `default_export=Done` | `Export(RunFinalised, Done, ...)` |
| the input must hold `inner_root`, or `InnerRootRequired` is raised | `record_root` says where, from the input; the outer `TriggerFired` still records that input |
| `EmbeddedInput` | any input the Topology's author chooses |

**The error.** `EmbeddedRunFailedError` is used again and not written anew; the supervisor reads its `inner_run_id` into `ProducerFailed`. When pass 6 removes the old embedding, this error stays.

A failed inner run writes a `RunFinalised` with a reason. An `Export` of `RunFinalised` is given it with that reason and can say so; the Producer then fails as well. The old form left that event out.

The face of `producer/` does not name the module, because it loads `record/` and `bus/`; the package root does, in card 158.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and one line of the form, one concept.
