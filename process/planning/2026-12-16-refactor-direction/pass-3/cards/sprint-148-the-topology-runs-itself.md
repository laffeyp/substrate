---
id: 148
status: pending
phase: 3
pass_kind: functional
---

# Sprint 148 — the Topology runs itself

## scope

`Topology` gains `run(record_root)`, which runs it into a fresh record, and `resume(record_root, initial)`, which goes on with a paused record by starting the Producer it is given. Each makes a `Runtime` of its own, so one Topology can be run many times. `tests/topology/test_run.py` covers both.

## prerequisites

- 134 (gives the `Runtime` its options and `resume_with`)
- 138, 147 (change `topology/topology.py` and `topology/runtime.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`, direction 21
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Topology.run()`, and "Comment 31, the form of a topology"
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/topology/run_result.py`

## signal contract

### Emits

- every lifecycle kind, as `Runtime.run` does; no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- `Runtime(root).run(topology)` keeps working and leaves the same record.
- The options and their defaults are written once, in `Runtime`.

## artifact contract

### Files created

- `tests/topology/test_run.py`

### Files modified

- `src/substrate/topology/topology.py`

### Edits

**`src/substrate/topology/topology.py`**, the imports of the standard library, as card 132 leaves them. Old:

```python
from enum import Enum as _Enum
from typing import Any
```

New:

```python
from enum import Enum as _Enum
from pathlib import Path
from typing import Any, Unpack
```

**`src/substrate/topology/topology.py`**, the last import. Old:

```python
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg
```

New:

```python
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg
from .run_result import RunResult
from .runtime import RunOptions, Runtime
```

**`src/substrate/topology/topology.py`**, in `Topology`. Old:

```python
    def as_fragment(self) -> Fragment:
```

New:

```python
    async def run(
        self,
        record_root: Path | str,
        *,
        name: str | None = None,
        persistent: bool = False,
        **options: Unpack[RunOptions],
    ) -> RunResult:
        return await Runtime(record_root, persistent=persistent, **options).run(self, name=name)

    async def resume(
        self, record_root: Path | str, initial: Initial[Any], **options: Unpack[RunOptions]
    ) -> RunResult:
        return await Runtime(record_root, persistent=True, **options).resume_with(self, initial)

    def as_fragment(self) -> Fragment:
```

**`tests/topology/test_run.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a Topology runs itself into a record, again, with options, and after a pause."""

from msgspec import Struct

from substrate.event.kinds import RUN_STARTED
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.policy import quiescence
from substrate.termination.recipes import any_of, pause_await_input
from substrate.topology.topology import Initial, Topology


class Line(Struct, frozen=True):
    text: str


class Approved(Struct, frozen=True):
    by: str


async def write(topic):
    for text in ("first", "second"):
        yield Line(text=f"{topic}: {text}")


async def approve(approval):
    yield approval


_APPROVER = Producer(approve, (Approved,))


class Essay(Topology):
    def __init__(self, topic, termination=None):
        writer = Producer(write, (Line,))
        super().__init__(
            producers=(writer, _APPROVER),
            initial=(Initial(writer, topic),),
            termination=termination,
        )


def _payloads(root, kind):
    return [frame["payload"] for frame in read_record(root) if frame["kind"] == kind]


async def test_a_named_topology_runs_itself_into_its_record(tmp_path):
    result = await Essay("tides").run(tmp_path, name="tides-essay")

    assert result.status == "finalised"
    assert result.record_root == str(tmp_path)
    assert _payloads(tmp_path, "Line") == [{"text": "tides: first"}, {"text": "tides: second"}]
    assert _payloads(tmp_path, RUN_STARTED)[0]["name"] == "tides-essay"


async def test_one_topology_runs_again_into_another_record(tmp_path):
    essay = Essay("tides")

    first = await essay.run(tmp_path / "first")
    second = await essay.run(tmp_path / "second")

    assert first.run_id != second.run_id
    assert _payloads(tmp_path / "first", "Line") == _payloads(tmp_path / "second", "Line")


async def test_a_run_is_recorded_with_the_options_it_was_given(tmp_path):
    await Essay("tides").run(tmp_path, admission=1, budget_us=500)

    config = _payloads(tmp_path, RUN_STARTED)[0]["config"]
    assert (config["admission"], config["budget_us"], config["hysteresis_k"]) == (1, 500, 3)


async def test_a_paused_topology_resumes_with_the_producer_it_is_given(tmp_path):
    def waits(context):
        return context.counts("Line") == 2 and context.counts("Approved") == 0

    essay = Essay("tides", any_of(pause_await_input(waits, "Approved"), quiescence()))

    paused = await essay.run(tmp_path, persistent=True)
    resumed = await essay.resume(tmp_path, Initial(_APPROVER, Approved(by="ada")))

    assert (paused.status, resumed.status) == ("paused", "finalised")
    assert resumed.run_id == paused.run_id
    assert _payloads(tmp_path, "Approved") == [{"by": "ada"}]
```

### Content assertions

- `sh -c 'test "$(grep -cE "async def (run|resume)\(" src/substrate/topology/topology.py)" -eq 2'`
- `sh -c 'for module in substrate.topology.topology substrate.topology.runtime substrate.runtime.run_result substrate.runtime.execution substrate.bus substrate.producer.embedded substrate.record.projections.graph; do uv run --locked --extra dev --python 3.12 python -c "import $module" || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py tests/topology/test_run.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py tests/topology/test_run.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/runtime tests/producer tests/test_structure.py tests/test_public_api.py` returns 0

## observation contract

### Expected runtime signals

- In the record of a run: `substrate.RunStarted` with the name and options given, the events of the Producers, and `substrate.RunFinalised` last.
- In the record of a resumed run: no second `substrate.RunStarted`, and `substrate.TriggerFired` with `factory` `approve` after the pause.

## rules

- 11: whoever has a Topology can run it and needs no second object.
- 12: both methods use the `Runtime`; `Unpack` passes its options on, so no default is written twice.
- 14: going on with a paused run is a method of its own, not a flag.
- 21: each test runs a Topology and reads its record.

## done criteria

`await SessionTopology(config).run(record_root)` is a whole run.

## notes

This is comment 5: "why can't the topology run itself". Direction 21 writes the call as `SessionTopology(config).run()`; the record's place has no default anywhere in substrate or its specs, so it is asked for.

`resume` keeps the order card 134 sets: the policy is first asked when the resuming Producer has emitted or ended, so `waits`, which pauses on counts alone, does not pause the run before `Approved` is recorded.

`Runtime.run` stays until pass 6. A caller that must reach a run while it goes on, to cancel a Producer or to start one, still makes the `Runtime` itself; `DECK-run.md` says what that leaves for pass 6.

Each second assertion begins an import at a module where a cycle could close: `topology/topology.py` now loads `topology/runtime.py`, which names the Topology for types only.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
