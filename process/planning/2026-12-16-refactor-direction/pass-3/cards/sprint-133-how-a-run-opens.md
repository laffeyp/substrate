---
id: 133
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 133 — how a run opens is in `topology/run_start.py`

## scope

`topology/run_start.py` is created. `initial_start` gives the start of an initial Producer, or the event that records why its input could not be built. `restore_run` gives what a resumed run takes from its record. `tests/topology/test_run_start.py` covers both. The old `runtime/run_start.py` stays until nothing uses it.

## prerequisites

- 003 (changes `record/read_model.py`)
- 124 (creates `producer/start.py`)
- 131 (creates `topology/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, "The rest of `runtime/`"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/run_start.py`
- `src/substrate/record/read_model.py`
- `src/substrate/producer/start.py`
- `src/substrate/topology/topology.py`, `class Initial`

## signal contract

### Emits

- none — no run uses the new module until card 134

### Consumes

- the files under `context_files`

### Invariants

- An initial Producer is recorded under the trigger id and the firing key `__initial__`.
- The counts are those of the record's latest run.

## artifact contract

### Files created

- `src/substrate/topology/run_start.py`
- `tests/topology/test_run_start.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/topology/run_start.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a run opens: the start of an initial Producer, and what a resumed run takes back."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from ..event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from ..producer.start import ProducerStart, prepare_start
from ..record.read_model import Record
from ..utils import describe_error

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from .topology import Initial


@dataclass(frozen=True)
class RestoredRun:
    run_id: str | None = None
    name: str | None = None
    is_finalised: bool = False
    counts: Counter[str] = field(default_factory=Counter)


def initial_start(record: RecordWriter, initial: Initial[Any]) -> ProducerStart | InputBuildFailed:
    try:
        return prepare_start(
            record,
            initial.producer.kind,
            initial.input,
            trigger_id=INITIAL_TRIGGER_ID,
            firing_key=INITIAL_TRIGGER_ID,
        )
    except Exception as exc:  # noqa: BLE001 — an input that cannot be recorded is recorded as such
        return InputBuildFailed(
            trigger_id=INITIAL_TRIGGER_ID, firing_key=INITIAL_TRIGGER_ID, error=describe_error(exc)
        )


def restore_run(frames: Iterable[dict[str, Any]]) -> RestoredRun:
    runs = Record.of(frames).runs()
    if not runs:
        return RestoredRun()
    latest = runs[-1]
    name = latest.frames[0]["payload"].get("name") if latest.run_id is not None else None
    return RestoredRun(
        run_id=latest.run_id,
        name=name if isinstance(name, str) else None,
        is_finalised=latest.finalised,
        counts=Counter(str(frame["kind"]) for frame in latest.frames),
    )
```

**`tests/topology/test_run_start.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the start of an initial Producer and what a resumed run takes from its record."""

import pytest

from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from substrate.producer.producer import Producer
from substrate.producer.start import ProducerStart
from substrate.record.record_writer import RecordWriter
from substrate.topology.run_start import RestoredRun, initial_start, restore_run
from substrate.topology.topology import Initial


async def writer(_input):
    yield None


_WRITER = Producer(writer, ())


@pytest.fixture
def record(tmp_path):
    record_writer = RecordWriter(tmp_path)
    yield record_writer
    record_writer.close()


def _frames(*kinds_and_payloads):
    return [
        {"seq": seq, "kind": kind, "payload": payload}
        for seq, (kind, payload) in enumerate(kinds_and_payloads)
    ]


def test_an_initial_producer_starts_under_the_initial_trigger(record):
    start = initial_start(record, Initial(_WRITER, {"topic": "tides"}))

    assert isinstance(start, ProducerStart)
    assert start.fired.trigger_id == start.fired.firing_key == INITIAL_TRIGGER_ID
    assert start.producer.kind == "writer"
    assert start.input == {"topic": "tides"}


def test_an_initial_input_that_cannot_be_recorded_is_a_recorded_failure(record):
    failed = initial_start(record, Initial(_WRITER, object()))

    assert isinstance(failed, InputBuildFailed)
    assert failed.trigger_id == INITIAL_TRIGGER_ID
    assert "InputTypeError" in failed.error


def test_an_empty_record_restores_nothing():
    assert restore_run([]) == RestoredRun()


def test_a_run_is_restored_from_the_latest_run_of_the_record():
    frames = _frames(
        (RUN_STARTED, {"run_id": "first"}),
        ("Draft", {}),
        (RUN_FINALISED, {}),
        (RUN_STARTED, {"run_id": "second", "name": "essay"}),
        ("Draft", {}),
        ("Draft", {}),
    )

    assert restore_run(frames) == RestoredRun(
        run_id="second",
        name="essay",
        is_finalised=False,
        counts={RUN_STARTED: 1, "Draft": 2},
    )


def test_a_finalised_run_is_restored_as_finalised():
    frames = _frames((RUN_STARTED, {"run_id": "only"}), (RUN_FINALISED, {}))

    restored = restore_run(frames)

    assert restored.is_finalised
    assert restored.run_id == "only"
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 131 leaves it. Old:

```
    registration.py
    topology.py
```

New:

```
    registration.py
    run_start.py
    topology.py
```

### Content assertions

- `sh -c '! grep -nE "InitialReg|ViewShape" src/substrate/topology/run_start.py'`
- `test -s tests/topology/test_run_start.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/run_start.py tests/topology/test_run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/run_start.py tests/topology/test_run_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the module yet.

## rules

- 12: `prepare_start`, `Record.runs` and `Counter` do the work.
- 16: the numbers of started and ended Producers are in the counts, and no longer beside them.
- 18: `restore_run` takes frames and returns values; the Views are folded by the Bus.

## done criteria

An initial Producer starts as a triggered one does, and a resumed run gets its id, name, end and counts in one value.

## notes

`fold_views` of the old module is `OpenBus.restore`. The module is named as the one it replaces.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
