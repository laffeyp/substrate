---
id: 134
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 134 — the machinery of a run drives the parts

## scope

`topology/runtime.py` is created and holds `Runtime`, the machinery under `Topology.run()`: the lock, the record, the writer loop and the close. It reads the Topology's parts, drives the open Bus, the Producer supervisor and the Terminator, and reads no private field of any of them. It can also start a Producer from outside a run, with `start_producer`, and resume a paused run with one, with `resume_with`. `tests/topology/test_runtime.py` covers it. The old `Runtime` stays in `runtime/execution.py` until card 136.

## prerequisites

- 128, 129, 130 (create `OpenBus`, the new `ProducerSupervisor` and `Terminator`)
- 125 (creates `Firing`)
- 132, 133 (give what a run reads from a Topology and from a record)
- 160 (lets the new class be the current run)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, both tables
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/execution.py`
- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/run_result.py`
- `src/substrate/bus/bus.py`, `run_writer_loop`
- `src/substrate/bus/open_bus.py`
- `src/substrate/producer/supervisor.py`
- `src/substrate/termination/terminator.py`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/run_start.py`
- `src/substrate/testing_support/runtime_faults.py`

## signal contract

### Emits

- none — no run but the tests of this card uses the new class until card 136

### Consumes

- the files under `context_files`

### Invariants

- The public methods, options, defaults and error texts of `Runtime` stay.
- `_flush_scheduled` and `_resume_bootstrap` keep their names, which `testing_support/runtime_faults.py` patches.
- The `config` of `RunStarted` keeps its six keys.
- A resumed run does not ask its TerminationPolicy until the event it was resumed with is recorded: for `resume`, the outside event; for `resume_with`, the first event of the Producer it was given, or that Producer's end, or the failure to build its input.

## artifact contract

### Files created

- `src/substrate/topology/runtime.py`
- `tests/topology/test_runtime.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/topology/runtime.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runtime, the machinery under `Topology.run()`: it opens a record, drives one run and closes."""

from __future__ import annotations

import asyncio
import logging
import time
from collections import Counter
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypedDict

import msgspec
from msgspec import UNSET
from ulid import ULID

from ..bus.open_bus import Message, OpenBus
from ..bus.phase import RunPhase
from ..bus.resolution import Emission, ExternalEmission
from ..event import Event
from ..event.kinds import VOCAB_VERSION
from ..event.lifecycle import (
    InputBuildFailed,
    ProducerCancelled,
    ProducerCompleted,
    ProducerFailed,
    RunFailureReason,
    RunFinalised,
    RunStarted,
)
from ..exceptions import FsyncError, RegistrationError
from ..producer.start import ProducerStart
from ..producer.supervisor import ProducerSupervisor
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, recover_open_segment
from ..record.record_writer import FsyncPolicy, Interval, RecordWriter
from ..record.sidecar import DiagnosticSidecar, WriterStatsSidecar
from ..runtime.external_event import ExternalEvent
from ..runtime.run_result import CURRENT_RUNTIME, RunResult, RunStatus
from ..termination.terminator import Terminator
from ..trigger.firing import Firing
from ..utils import describe_error
from .run_start import initial_start, restore_run

if TYPE_CHECKING:
    from ..producer.producer import Body
    from .topology import Initial, Topology

BUDGET_US = 100
HYSTERESIS_K = 3
_QUIESCENCE_POLL_S = 0.01
_STUCK_QUIESCENT_POLLS = 2
_LOG = logging.getLogger(__name__)


class RunOptions(TypedDict, total=False):
    fsync: FsyncPolicy
    admission: int
    budget_us: int
    hysteresis_k: int
    writer_stats: bool
    diagnostics: bool


@dataclass(frozen=True)
class _LiveRun:
    topology: Topology
    bodies: Mapping[str, Body[Any, Any]]
    record: RecordWriter
    bus: OpenBus
    supervisor: ProducerSupervisor
    terminator: Terminator
    diagnostics: DiagnosticSidecar | None
    statistics: WriterStatsSidecar | None


class Runtime:
    def __init__(
        self,
        record_root: Path | str,
        *,
        persistent: bool = False,
        fsync: FsyncPolicy = Interval(100),
        admission: int = 1024,
        budget_us: int = BUDGET_US,
        hysteresis_k: int = HYSTERESIS_K,
        writer_stats: bool = False,
        diagnostics: bool = False,
    ) -> None:
        if admission <= 0:
            raise ValueError("admission bound must be > 0")
        self._record_root = Path(record_root)
        self._persistent = persistent
        self._fsync = fsync
        self._admission = admission
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        self._writer_stats = writer_stats
        self._diagnostics = diagnostics
        self._used = False
        self._run_id = str(ULID())
        self._awaited_instance: str | None = None
        self._live: _LiveRun | None = None
        self._loop: asyncio.AbstractEventLoop | None = None

    @property
    def record_root(self) -> Path:
        return self._record_root

    @property
    def loop(self) -> asyncio.AbstractEventLoop | None:
        return self._loop

    async def run(self, topology: Topology, *, name: str | None = None) -> RunResult:
        return await self._drive(topology, name=name)

    async def resume(self, topology: Topology, *, resume_event: object) -> RunResult:
        self._refuse_unless_persistent()
        outside = ExternalEvent(resume_event, "resume")
        outside.refuse_reserved()
        return await self._drive(topology, resumed_by=outside)

    async def resume_with(self, topology: Topology, initial: Initial[Any]) -> RunResult:
        self._refuse_unless_persistent()
        topology.refuse_undeclared(initial)
        return await self._drive(topology, resumed_by=initial)

    def is_running(self) -> bool:
        return (
            self._loop is not None
            and self._live is not None
            and self._live.bus.phase is RunPhase.RUNNING
        )

    def live_instances(self) -> dict[str, str]:
        return {} if self._live is None else self._live.supervisor.live_instances()

    def cancel_producer(
        self, instance: str, *, cause: str = "external", caller: str | None = None
    ) -> dict[str, Any] | None:
        live = self._live_run("cancel_producer")
        return live.supervisor.cancel_producer(instance, cause=cause, caller=caller)

    def start_producer(self, initial: Initial[Any]) -> None:
        live = self._live_run("start_producer")
        live.topology.refuse_undeclared(initial)
        live.bus.put(initial_start(live.record, initial))

    def inject_event(self, event: object) -> None:
        outside = ExternalEvent(event, "inject")
        emission = ExternalEmission(outside.kind, outside.validate())
        self._live_run("inject_event").bus.put(emission)

    def _live_run(self, caller: str) -> _LiveRun:
        if self._live is None:
            raise RuntimeError(f"{caller} called before Runtime.run/.resume; no live state")
        return self._live

    def _refuse_unless_persistent(self) -> None:
        if not self._persistent:
            raise RegistrationError(
                "resume requires persistent=True: only a persistent-bus run can pause and "
                "resume across processes (F-TERM-3 / F-PERS-2)."
            )

    async def _drive(
        self,
        topology: Topology,
        *,
        name: str | None = None,
        resumed_by: ExternalEvent | Initial[Any] | None = None,
    ) -> RunResult:
        if self._used:
            raise RuntimeError("RuntimeAlreadyUsedError: a Runtime is single-use")
        self._used = True
        started_at = time.monotonic()
        topology.validate()
        bodies = topology.bodies_for_run()
        with self._locked():
            frames = self._recover(resumed_by)
            live = self._open(topology, bodies, is_resumed=resumed_by is not None)
            is_record_open = True
            with self._current(live):
                try:
                    if resumed_by is None:
                        self._bootstrap(live, name)
                    else:
                        self._resume_bootstrap(live, frames, resumed_by)
                    self._flush_scheduled()
                    await self._write_until_done(live)
                except FsyncError:
                    live.bus.mark_failed()
                    is_record_open = False
                except Exception as exc:  # noqa: BLE001 — the boundary of a run: what breaks it is recorded as its end
                    live.bus.fail(
                        RunFinalised(
                            reason=RunFailureReason.KERNEL_ERROR, error=describe_error(exc)
                        )
                    )
                finally:
                    await live.supervisor.cancel_all()
                    if is_record_open:
                        self._close_record(live)
                    _flush_sidecars(live)
        return RunResult(
            run_id=self._run_id,
            record_root=str(self._record_root),
            status=RunStatus(live.bus.phase.value),
            final_event=live.bus.last_event,
            elapsed_seconds=time.monotonic() - started_at,
            finalisation_payload=live.terminator.finalisation_payload,
        )

    @contextmanager
    def _locked(self) -> Iterator[None]:
        if not self._persistent:
            yield
            return
        lock_fd = locking.acquire_lock(self._record_root, start_time=time.time())
        try:
            yield
        finally:
            locking.release_lock(lock_fd)

    @contextmanager
    def _current(self, live: _LiveRun) -> Iterator[None]:
        self._live = live
        self._loop = asyncio.get_running_loop()
        token = CURRENT_RUNTIME.set(self)
        try:
            yield
        finally:
            CURRENT_RUNTIME.reset(token)
            self._loop = None

    def _recover(self, resumed_by: object) -> list[dict[str, Any]]:
        if resumed_by is not None:
            return recover_and_read(self._record_root, resolve_blobs=True)
        if self._record_root.exists() and hot_segment(self._record_root) is not None:
            recover_open_segment(self._record_root)
        return []

    def _open(
        self, topology: Topology, bodies: Mapping[str, Body[Any, Any]], *, is_resumed: bool
    ) -> _LiveRun:
        record = RecordWriter(self._record_root, fsync=self._fsync, resume=is_resumed)
        diagnostics = DiagnosticSidecar(self._record_root) if self._diagnostics else None
        bus = OpenBus(
            record,
            producers=topology.producers,
            views=topology.views,
            routes=topology.routes,
            firings=[
                Firing(
                    trigger,
                    record,
                    budget_us=self._budget_us,
                    hysteresis_k=self._hysteresis_k,
                    diagnostics=diagnostics,
                )
                for trigger in topology.triggers
            ],
            admission=self._admission,
        )
        supervisor = ProducerSupervisor(topology.producers, bodies, bus)
        return _LiveRun(
            topology=topology,
            bodies=bodies,
            record=record,
            bus=bus,
            supervisor=supervisor,
            terminator=Terminator(
                topology.termination_policy, bus, record, supervisor.cancel_others
            ),
            diagnostics=diagnostics,
            statistics=WriterStatsSidecar(self._record_root) if self._writer_stats else None,
        )

    def _bootstrap(self, live: _LiveRun, name: str | None) -> None:
        live.bus.process(self._run_started(live, name=name))
        for initial in live.topology.initial:
            live.bus.process(initial_start(live.record, initial))

    def _resume_bootstrap(
        self,
        live: _LiveRun,
        frames: list[dict[str, Any]],
        resumed_by: ExternalEvent | Initial[Any],
    ) -> None:
        restored = restore_run(frames)
        recorded = msgspec.convert(frames, list[Event])
        if restored.is_finalised:
            live.bus.restore(recorded, Counter())
            live.bus.process(
                self._run_started(live, name=restored.name, previous_run_id=restored.run_id)
            )
        else:
            live.bus.restore(recorded, restored.counts)
            self._run_id = restored.run_id or self._run_id
        message = _message_from_outside(live.record, resumed_by)
        if isinstance(message, ProducerStart):
            self._awaited_instance = message.producer.instance
        live.bus.process(message)

    def _run_started(
        self, live: _LiveRun, *, name: str | None, previous_run_id: str | None = None
    ) -> RunStarted:
        return RunStarted(
            run_id=self._run_id,
            name=name if name is not None else UNSET,
            previous_run_id=previous_run_id if previous_run_id is not None else UNSET,
            topology=live.topology.manifest(live.bodies),
            baseline=live.topology.baseline,
            config={
                "fsync": type(self._fsync).__name__,
                "admission": self._admission,
                "budget_us": self._budget_us,
                "hysteresis_k": self._hysteresis_k,
                "replay_ceiling": _replay_ceiling(live.topology),
                "vocab_version": VOCAB_VERSION,
            },
        )

    def _flush_scheduled(self) -> None:
        live = self._live_run("_flush_scheduled")
        for start in live.bus.take_starts():
            live.supervisor.start(start)

    async def _write_until_done(self, live: _LiveRun) -> None:
        bus, terminator = live.bus, live.terminator
        stuck_polls = 0
        while bus.phase is RunPhase.RUNNING:
            try:
                batch = await asyncio.wait_for(bus.next_batch(), timeout=_QUIESCENCE_POLL_S)
            except TimeoutError:
                if bus.is_quiescent:
                    terminator.consult(None)
                    stuck_polls += 1
                if bus.phase is RunPhase.RUNNING and stuck_polls >= _STUCK_QUIESCENT_POLLS:
                    terminator.fail_stuck_quiescent()
                continue
            stuck_polls = 0
            for message in batch:
                if bus.phase is not RunPhase.RUNNING:
                    break
                bus.process(message)
                self._flush_scheduled()
                if _is_emission_or_end_of(self._awaited_instance, message):
                    self._awaited_instance = None
                if self._awaited_instance is None:
                    terminator.consult(bus.last_event)
            if live.statistics is not None:
                live.statistics.sample(bus.statistics())

    def _close_record(self, live: _LiveRun) -> None:
        try:
            live.record.write_manifest(
                replay_ceiling=_replay_ceiling(live.topology), extra={"run_id": self._run_id}
            )
            live.record.close()
        except FsyncError:
            live.bus.mark_failed()


def _message_from_outside(
    record: RecordWriter, outside: ExternalEvent | Initial[Any]
) -> ExternalEmission | ProducerStart | InputBuildFailed:
    if isinstance(outside, ExternalEvent):
        return ExternalEmission(outside.kind, outside.canonicalise())
    return initial_start(record, outside)


def _is_emission_or_end_of(instance: str | None, message: Message) -> bool:
    return (
        isinstance(message, Emission | ProducerCompleted | ProducerFailed | ProducerCancelled)
        and message.producer.instance == instance
    )


def _replay_ceiling(topology: Topology) -> str:
    return "3b" if topology.has_wall_clock_cooldown else "3a"


def _flush_sidecars(live: _LiveRun) -> None:
    for sidecar in (live.diagnostics, live.statistics):
        if sidecar is None:
            continue
        try:
            sidecar.flush()
        except OSError as exc:
            _LOG.warning("%s was not written: %s", sidecar.path, describe_error(exc))
```

**`tests/topology/test_runtime.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a Producer started from outside its run, and a paused run resumed with one."""

import asyncio

import pytest
from msgspec import Struct

from substrate.event.kinds import INPUT_BUILD_FAILED, TERMINATION_MATCHED
from substrate.exceptions import RegistrationError
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.recipes import any_of, pause_await_input
from substrate.termination.policy import quiescence
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger


class Drafted(Struct, frozen=True):
    words: int


class Approved(Struct, frozen=True):
    by: str


class Published(Struct, frozen=True):
    by: str


async def draft(_input):
    await asyncio.sleep(0.05)
    yield Drafted(words=100)


async def approve(approval):
    yield approval


async def publish(approval):
    yield Published(by=approval.by)


_DRAFTER = Producer(draft, (Drafted,))
_APPROVER = Producer(approve, (Approved,))
_PUBLISHER = Producer(publish, (Published,))


def _publishing(termination=None):
    return Topology(
        producers=(_DRAFTER, _APPROVER, _PUBLISHER),
        triggers=(Trigger(on=Approved, start=_PUBLISHER, input=lambda context: context.event),),
        initial=(Initial(_DRAFTER, None),),
        termination=termination or quiescence(),
    )


def _is_waiting(context):
    return context.counts("Drafted") == 1 and context.counts("Approved") == 0


def _events(root):
    return [frame for frame in read_record(root) if not frame["kind"].startswith("substrate.")]


async def test_a_producer_started_from_outside_is_recorded_and_triggers(tmp_path):
    runtime = Runtime(tmp_path)

    async def approve_while_it_runs():
        while not runtime.is_running():
            await asyncio.sleep(0)
        runtime.start_producer(Initial(_APPROVER, Approved(by="ada")))

    result, _ = await asyncio.gather(runtime.run(_publishing()), approve_while_it_runs())

    assert result.status == "finalised"
    by_kind = {frame["kind"]: frame for frame in _events(tmp_path)}
    assert by_kind["Approved"]["producer"]["kind"] == "approve"
    assert by_kind["Published"]["payload"] == {"by": "ada"}


async def test_a_paused_run_goes_on_with_the_producer_it_is_given(tmp_path):
    topology = _publishing(any_of(pause_await_input(_is_waiting, "Approved"), quiescence()))

    paused = await Runtime(tmp_path, persistent=True).run(topology)
    resumed = await Runtime(tmp_path, persistent=True).resume_with(
        topology, Initial(_APPROVER, Approved(by="ada"))
    )

    assert (paused.status, resumed.status) == ("paused", "finalised")
    assert resumed.run_id == paused.run_id
    assert [frame["kind"] for frame in _events(tmp_path)] == ["Drafted", "Approved", "Published"]
    seqs = [frame["seq"] for frame in read_record(tmp_path)]
    assert seqs == list(range(len(seqs)))


async def test_a_run_resumed_with_an_input_it_cannot_record_is_paused_again(tmp_path):
    topology = _publishing(any_of(pause_await_input(_is_waiting, "Approved"), quiescence()))
    await Runtime(tmp_path, persistent=True).run(topology)

    resumed = await Runtime(tmp_path, persistent=True).resume_with(
        topology, Initial(_APPROVER, object())
    )

    assert resumed.status == "paused"
    kinds = [frame["kind"] for frame in read_record(tmp_path)]
    assert kinds[-2:] == [INPUT_BUILD_FAILED, TERMINATION_MATCHED]


async def test_an_undeclared_producer_cannot_resume_a_run(tmp_path):
    stranger = Producer(approve, (Approved,), key="stranger")

    with pytest.raises(RegistrationError, match="unknown Producer kind"):
        await Runtime(tmp_path, persistent=True).resume_with(
            _publishing(), Initial(stranger, Approved(by="eve"))
        )


async def test_a_runtime_drives_one_run(tmp_path):
    runtime = Runtime(tmp_path)
    await runtime.run(_publishing())

    with pytest.raises(RuntimeError, match="single-use"):
        await runtime.run(_publishing())
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 133 leaves it. Old:

```
    run_start.py
    topology.py
```

New:

```
    run_start.py
    runtime.py
    topology.py
```

### Content assertions

- `sh -c '! grep -nE "Registration[^E]|to_registration|getattr" src/substrate/topology/runtime.py'`
- `uv run --locked --extra dev --python 3.12 ruff check --select SLF001,FBT001 src/substrate/topology/runtime.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/runtime.py tests/topology/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/runtime.py tests/topology/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- In the record of the second test: `substrate.RunStarted`, the events of `draft`, `substrate.TerminationMatched` with `pause-await-input`, then `substrate.TriggerFired` with `trigger_id` `__initial__` and `factory` `approve`, `substrate.ProducerStarted`, `Approved` with a Producer, and at the end `substrate.RunFinalised`.

## rules

- 11: the run knows the parts by their methods; the Bus keeps its own state.
- 14: the 99 lines of the old `_drive` become steps that are named; `run`, `resume` and `resume_with` say what each begins with.
- 15: `_LiveRun` is complete once it is made, so nothing asks with `getattr` whether a part of it exists yet.
- 19: an error ends the run and is recorded; a sidecar that cannot be written is logged.
- 20: the supervisor's tasks are cancelled and waited for before the record is closed.

## done criteria

The new `Runtime` runs, pauses and resumes a Topology from its parts, and takes a Producer from outside.

## notes

This is the second half of comment 5, "The runtime contains the mechanisms for making it run." `Topology.run()` uses it from card 148.

**Outside events.** An outside event is what a Producer yields, so the two new doors start a Producer. `start_producer` is called on the run's event loop, as `inject_event` is; from another thread, `loop.call_soon_threadsafe(runtime.start_producer, initial)`.

**When a resumed run asks its policy.** A policy may pause on counts alone, as `paused_when` in `tests/support/pause_resume.py` does: one event is there and another is not yet. The old resume writes the outside event before the policy is first asked. A Producer's event comes after its `TriggerFired` and its `ProducerStarted`, and a policy asked after either would pause the run again and the event would be lost. So the run keeps the instance it was resumed with and asks from that instance's first message on. Until then the instance is running, so the run is not quiescent either. An event of the Producer that is recorded as invalid counts as its first. The test's policy pauses on counts alone.

**`start_producer` does not wait for admission**, as a Trigger's start does not; the events its body yields do.

**After an `FsyncError`** the record is not closed, because `RecordWriter` has closed its file already; the manifest is not written, as today. A cancelled run closes its record and raises on.

**`frames` are converted at once**, where they were converted one at a time; both read the whole record.

The result takes `RunStatus` from the old module by its string until card 147.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and one line of the form, one concept.
