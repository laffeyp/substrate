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
