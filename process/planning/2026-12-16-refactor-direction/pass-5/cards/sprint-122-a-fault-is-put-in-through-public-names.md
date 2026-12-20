---
id: 122
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 122 — a fault is put into a run through public names

## scope

`src/substrate_testing/runtime_faults.py` patches `ProducerSupervisor.start` and `restore_run`, two public names, in place of two private methods of `Runtime`. `time_budget.py` runs its Topology by `topology.run()` and imports nothing from a deprecated path.

## prerequisites

- 112 (moves both modules)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/runtime_faults.py`
- `src/substrate_testing/time_budget.py`
- `src/substrate/producer/supervisor.py`
- `src/substrate/topology/runtime.py`, as card 004 leaves it
- `src/substrate/topology/run_start.py`, as card 003 leaves it
- `tests/runtime/test_cancel_before_start.py`
- `tests/runtime/test_hold_resumed_run_start.py`

## signal contract

### Emits

- none of its own; a cancelled Producer is recorded as `substrate.ProducerCancelled`, as today

### Consumes

- the files under `context_files`

### Invariants

- `cancel_on_creation` cancels a Producer of a kind in its set before the Producer's body begins, with the cause `external` and the caller `test:bootstrap-esc`.
- `hold_resumed_run_start` keeps the loop of a resumed run busy before the run works out what its record holds.
- `run_as_recorded` gives the same frames.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_testing/runtime_faults.py`
- `src/substrate_testing/time_budget.py`

### Edits

**`runtime_faults.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Patches a run for tests: cancel a new Producer at once, or hold a resumed run's start."""

from __future__ import annotations

import time
from collections.abc import Callable

import pytest

from substrate.producer.start import ProducerStart
from substrate.producer.supervisor import ProducerSupervisor
from substrate.topology.run_start import restore_run


def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    kinds: set[str] = set()
    start_producer = ProducerSupervisor.start

    def start_then_cancel(self: ProducerSupervisor, start: ProducerStart) -> None:
        start_producer(self, start)
        if start.producer.kind in kinds:
            self.cancel_producer(
                start.producer.instance, cause="external", caller="test:bootstrap-esc"
            )

    monkeypatch.setattr(ProducerSupervisor, "start", start_then_cancel)
    return kinds


def _delayed[**P, R](function: Callable[P, R], seconds: float) -> Callable[P, R]:
    def call_later(*positional: P.args, **named: P.kwargs) -> R:
        time.sleep(seconds)
        return function(*positional, **named)

    return call_later


def hold_resumed_run_start(monkeypatch: pytest.MonkeyPatch, seconds: float) -> None:
    held = _delayed(restore_run, seconds)
    monkeypatch.setattr("substrate.topology.runtime.restore_run", held)
```

**`time_budget.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs a topology with no time budget and reads its record back with the default budget."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate.event.kinds import RUN_STARTED
from substrate.record.record_reader import read_record
from substrate.topology.runtime import BUDGET_US
from substrate.topology.topology import Topology

NO_BUDGET_US = 10**9


async def run_as_recorded(root: Path, topology: Callable[[], Topology]) -> list[dict[str, Any]]:
    await topology().run(root, budget_us=NO_BUDGET_US)
    envelopes = list(read_record(root))
    started = next(envelope for envelope in envelopes if envelope["kind"] == RUN_STARTED)
    started["payload"]["config"]["budget_us"] = BUDGET_US
    return envelopes
```

### Content assertions

- `sh -c '! grep -nE "\._[a-z]|substrate\.runtime" src/substrate_testing/runtime_faults.py src/substrate_testing/time_budget.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/runtime_faults.py src/substrate_testing/time_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,ASYNC251 src/substrate_testing/runtime_faults.py src/substrate_testing/time_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/runtime_faults.py src/substrate_testing/time_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_cancel_before_start.py tests/runtime/test_hold_resumed_run_start.py tests/examples tests/topologies/code_review/test_code_review_golden_master.py tests/test_structure.py` returns 0

## observation contract

`tests/runtime/test_cancel_before_start.py` runs a Topology whose Producer is cancelled before it starts, and reads `ProducerStarted` and then `ProducerCancelled` from the record. `tests/runtime/test_hold_resumed_run_start.py` resumes a paused run with the hold, and measures two seconds.

## rules

- 12: `topology.run()` takes the budget, so no Runtime is made by hand.
- 15: what is patched is the interface of each part, not its insides.
- 17: the kind of the run's start is read from its home.

## done criteria

`SLF001` finds nothing in the package.

## notes

The supervisor starts one Producer in each call of `start`, so the patch no longer compares the live instances before and after a flush. Between the start and the cancel nothing awaits, so the body has not begun, as before.

`restore_run` is the first call of a resumed run after its record is read into memory, and it runs on the loop. The old patch slept just before the method that calls it.

`substrate.topology.runtime.restore_run` is patched where `Runtime` looks it up.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
