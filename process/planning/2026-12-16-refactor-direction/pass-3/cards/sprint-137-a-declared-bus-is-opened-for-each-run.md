---
id: 137
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 137 — the Bus is a part, opened for each run

## scope

`bus/bus.py` holds the `Bus` as the part a Topology declares: the Producers that write to it, and the Views, Triggers and Routes it gives each event to. `open(record)` gives the `OpenBus` of one run. The old class, which no run has used since card 136, goes. `tests/bus/test_bus.py` holds that one declared Bus serves many runs.

## prerequisites

- 125, 128 (create `Firing` and `OpenBus`)
- 136 (leaves no run on the old `Bus`)
- 161 (removes the last module that takes the old `Bus` as a type)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the rows of the Bus
- `src/substrate/bus/bus.py`
- `src/substrate/bus/__init__.py`
- `src/substrate/bus/open_bus.py`
- `src/substrate/trigger/firing.py`
- `tests/bus/test_open_bus.py`

## signal contract

### Emits

- none — no run uses the declared Bus until card 138

### Consumes

- the files under `context_files`

### Invariants

- `substrate.Bus` is still the class of the Bus.

## artifact contract

### Files created

- `tests/bus/test_bus.py`

### Files modified

- `src/substrate/bus/bus.py`

### Edits

**`src/substrate/bus/bus.py`**, from line 3 to the end of the file, as card 159 leaves it. Old: every line from

```python
"""The Bus: the single writer that admits events, orders them, and runs the append cycle."""
```

to the last line,

```python
            )
```

New:

```python
"""Bus, the part that joins the Producers of a Topology to its Views, Triggers and Routes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from ..trigger.firing import Firing
from .open_bus import OpenBus

if TYPE_CHECKING:
    from ..producer.producer import Producer
    from ..record.record_writer import RecordWriter
    from ..record.sidecar import DiagnosticSidecar
    from ..route import Route
    from ..trigger import Trigger
    from ..view.view import View


@dataclass(frozen=True)
class Bus:
    producers: tuple[Producer[Any, Any], ...]
    views: tuple[View[Any], ...] = ()
    triggers: tuple[Trigger[Any, Any], ...] = ()
    routes: tuple[Route[Any, Any], ...] = ()

    def open(
        self,
        record: RecordWriter,
        *,
        admission: int,
        budget_us: int,
        hysteresis_k: int,
        diagnostics: DiagnosticSidecar | None = None,
    ) -> OpenBus:
        firings = [
            Firing(
                trigger,
                record,
                budget_us=budget_us,
                hysteresis_k=hysteresis_k,
                diagnostics=diagnostics,
            )
            for trigger in self.triggers
        ]
        return OpenBus(
            record,
            producers=self.producers,
            views=self.views,
            routes=self.routes,
            firings=firings,
            admission=admission,
        )
```

**`tests/bus/test_bus.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that one declared Bus is opened for each run with nothing of another run in it."""

from msgspec import Struct

from substrate.bus import Bus
from substrate.bus.resolution import Emission
from substrate.event import ProducerRef
from substrate.producer.producer import Producer
from substrate.record.record_writer import RecordWriter
from substrate.trigger import Once, Trigger
from substrate.view.standard import kind_count


class Draft(Struct, frozen=True):
    words: int


async def writer(_input):
    yield Draft(words=1)


async def judge(_count):
    yield None


_WRITER = Producer(writer, (Draft,))
_JUDGE = Producer(judge, ())
_DRAFTS = kind_count(Draft)
_BUS = Bus(
    producers=(_WRITER, _JUDGE),
    views=(_DRAFTS,),
    triggers=(
        Trigger(on=Draft, start=_JUDGE, input=lambda context: context[_DRAFTS], policy=Once()),
    ),
)
_INSTANCE = ProducerRef(kind="writer", instance="01W")


def _judged_after_two_drafts(root):
    record = RecordWriter(root)
    opened = _BUS.open(record, admission=8, budget_us=10**9, hysteresis_k=3)
    for words in (1, 2):
        opened.process(Emission(_INSTANCE, Draft(words=words)))
    record.close()
    return [start.input for start in opened.take_starts()]


def test_each_run_folds_and_fires_from_the_beginning(tmp_path):
    first = _judged_after_two_drafts(tmp_path / "first")
    second = _judged_after_two_drafts(tmp_path / "second")

    assert first == second == [1]


def test_a_run_leaves_the_declared_view_as_it_was(tmp_path):
    _judged_after_two_drafts(tmp_path)

    assert _DRAFTS.value() == 0
```

### Content assertions

- `test -s tests/bus/test_bus.py`
- `uv run --locked --extra dev --python 3.12 ruff check --select SLF001,FBT001 src/substrate/bus`
- `sh -c '! grep -nE "Registration|runtime" src/substrate/bus/bus.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py tests/bus/test_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py tests/bus/test_bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/runtime/test_runtime.py tests/test_structure.py tests/test_public_api.py` returns 0

## observation contract

None beyond the tests.

## rules

- 11: the Bus's interface is what it joins and `open`; each run's state is the open Bus's.
- 15: the declared Bus holds nothing that a run changes, so every run of a Topology can share it.
- 21: each test opens a Bus, gives it events and reads what it hands out.

## done criteria

`Bus` is a declared part, and two runs of one Bus give the same answer.

## notes

This answers comment 1: the Bus has its relation to Producers, Views, Triggers and Routes in its own fields, and no `Registration` stands between.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
