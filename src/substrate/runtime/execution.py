# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Runtime opens the record of one run, builds its Bus and Producer supervisor, and runs it."""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Any

from msgspec import UNSET
from ulid import ULID

from ..bus import Bus
from ..event import Event
from ..event.kinds import VOCAB_VERSION
from ..event.lifecycle import RunStarted
from ..exceptions import FsyncError, RegistrationError
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, recover_open_segment
from ..record.record_writer import FsyncPolicy, Interval, RecordWriter
from ..record.sidecar import DiagnosticSidecar, WriterStatsSidecar
from ..topology.registration import Registrable, Registration
from .external_event import ExternalEvent
from .payload_resolution import ExternalEmission
from .producer_supervisor import ProducerSupervisor
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus
from .run_start import fold_views, opening_frames, restore_run
from .run_terminator import RunTerminator

BUDGET_US = 100
HYSTERESIS_K = 3
_QUIESCENCE_POLL_S = 0.01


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
        self._loop: asyncio.AbstractEventLoop | None = None
        self._admission_bound = admission
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        self._writer_stats = writer_stats
        self._diagnostics = diagnostics
        self._used = False
        self._established = False
        self._phase: RunPhase = RunPhase.RUNNING
        self._run_id: str = ""
        self._run_name: str | None = None
        self._replay_ceiling: str = "3a"
        self._record_closed = False
        self._last_event: Event | None = None
        self._final_event: Event | None = None

    async def run(self, topology: Registrable, *, name: str | None = None) -> RunResult:
        self._run_name = name
        return await self._drive(topology, resume_event=None)

    async def resume(self, topology: Registrable, *, resume_event: object) -> RunResult:
        if not self._persistent:
            raise RegistrationError(
                "resume requires persistent=True: only a persistent-bus run can pause and "
                "resume across processes (F-TERM-3 / F-PERS-2)."
            )
        ExternalEvent(resume_event, "resume").refuse_reserved()
        return await self._drive(topology, resume_event=resume_event)

    async def _drive(self, topology: Registrable, *, resume_event: object) -> RunResult:
        if self._used:
            raise RuntimeError("RuntimeAlreadyUsedError: a Runtime is single-use")
        self._used = True
        resuming = resume_event is not None
        started = time.monotonic()

        reg = topology.to_registration()
        self._reg = reg
        if reg.termination is None:
            raise ValueError(
                "Registration.termination is unset; Topology.to_registration() lowers the default"
            )
        self._termination = reg.termination

        lock_fd: int | None = None
        record: RecordWriter | None = None
        self._diag = None
        self._stats = None

        if self._persistent:
            lock_fd = locking.acquire_lock(self._record_root, start_time=time.time())
        self._resume_envelopes: list[dict[str, Any]] = []
        try:
            if resuming:
                self._resume_envelopes = recover_and_read(self._record_root, resolve_blobs=True)
            elif self._record_root.exists() and hot_segment(self._record_root) is not None:
                recover_open_segment(self._record_root)
            record = RecordWriter(self._record_root, fsync=self._fsync, resume=resuming)
        except BaseException:
            if lock_fd is not None:
                locking.release_lock(lock_fd)
            raise
        self._record = record
        self.terminator = RunTerminator(self, self._termination)
        self._diag = DiagnosticSidecar(self._record_root) if self._diagnostics else None
        self._stats = WriterStatsSidecar(self._record_root) if self._writer_stats else None
        try:
            self._run_id = str(ULID())
            self._replay_ceiling = "3b" if reg.has_wall_clock_cooldown else "3a"
            self._established = True
            _ctx_token = CURRENT_RUNTIME.set(self)
            self._bus = Bus(
                reg,
                record,
                self,
                budget_us=self._budget_us,
                hysteresis_k=self._hysteresis_k,
                admission_bound=self._admission_bound,
                poll_s=_QUIESCENCE_POLL_S,
                diagnostics=self._diag,
            )
            self._supervisor = ProducerSupervisor(reg, self._bus)
            self._loop = asyncio.get_running_loop()
            if resuming:
                self._resume_bootstrap(topology, reg, resume_event)
            else:
                self._bootstrap(topology, reg)
            self._flush_scheduled()
            await self._bus.run_writer_loop()
        except FsyncError:
            if self._established:
                self._phase = RunPhase.FAILED
                self._record_closed = True
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            if self._established:
                self._phase = RunPhase.FAILED
                self.terminator.record_kernel_error(exc)
        finally:
            sup: ProducerSupervisor | None = getattr(self, "_supervisor", None)
            if sup is not None and sup.tasks:
                for t in sup.tasks:
                    t.cancel()
                await asyncio.gather(*sup.tasks, return_exceptions=True)
            if record is not None and (not self._established or not self._record_closed):
                try:
                    record.write_manifest(
                        replay_ceiling=self._replay_ceiling if self._established else "3a",
                        extra={"run_id": self._run_id if self._established else ""},
                    )
                    record.close()
                except FsyncError:
                    if self._established:
                        self._phase = RunPhase.FAILED
            for sink in (self._diag, self._stats):
                if sink is not None:
                    try:
                        sink.flush()
                    except OSError:
                        pass
            if lock_fd is not None:
                locking.release_lock(lock_fd)
            self._loop = None
            try:
                CURRENT_RUNTIME.reset(_ctx_token)
            except (LookupError, NameError):
                pass

        status = self._status()
        return RunResult(
            run_id=self._run_id if self._established else "",
            record_root=str(self._record_root),
            status=status,
            final_event=self._final_event if self._established else None,
            elapsed_seconds=time.monotonic() - started,
            finalisation_payload=self.terminator.final_payload if self._established else None,
        )

    def _status(self) -> RunStatus:
        if not self._established or self._phase is RunPhase.FAILED:
            return RunStatus.FAILED
        if self._phase is RunPhase.PAUSED:
            return RunStatus.PAUSED
        return RunStatus.FINALISED

    def _build_run_started(
        self,
        topology: Registrable,
        reg: Registration,
        *,
        name: str | None,
        previous_run_id: str | None = None,
    ) -> RunStarted:
        return RunStarted(
            run_id=self._run_id,
            name=name if name is not None else UNSET,
            previous_run_id=previous_run_id if previous_run_id is not None else UNSET,
            topology=topology.describe(reg),
            baseline=reg.baseline,
            config={
                "fsync": type(self._fsync).__name__,
                "admission": self._admission_bound,
                "budget_us": self._budget_us,
                "hysteresis_k": self._hysteresis_k,
                "replay_ceiling": self._replay_ceiling,
                "vocab_version": VOCAB_VERSION,
            },
        )

    def _bootstrap(self, topology: Registrable, reg: Registration) -> None:
        opening = self._build_run_started(topology, reg, name=self._run_name)
        for frame in opening_frames(self._record, opening, reg.initials):
            self._bus.process_event(frame.event)
            if frame.scheduled is not None:
                self._bus.scheduled.append(frame.scheduled)

    def _resume_bootstrap(
        self, topology: Registrable, reg: Registration, resume_event: object
    ) -> None:
        bus = self._bus
        restored = restore_run(self._resume_envelopes)
        fold_views(self._resume_envelopes, reg.views)
        bus.next_seq = restored.next_seq
        if restored.finalised:
            opening = self._build_run_started(
                topology, reg, name=restored.name, previous_run_id=restored.run_id
            )
            bus.process_event(opening)
        else:
            if restored.run_id is not None:
                self._run_id = restored.run_id
            bus.counts.update(restored.counts)
            bus.started_total = restored.started_total
            bus.ended_total = restored.ended_total
        external = ExternalEvent(resume_event, "resume")
        bus.process_event(ExternalEmission(external.kind, external.canonicalise()))

    def _flush_scheduled(self) -> None:
        self._supervisor.flush_scheduled()

    @property
    def loop(self) -> asyncio.AbstractEventLoop | None:
        return self._loop

    def is_running(self) -> bool:
        return self._loop is not None and self._phase is RunPhase.RUNNING

    def live_instances(self) -> dict[str, str]:
        sup: ProducerSupervisor | None = getattr(self, "_supervisor", None)
        return sup.live_instances() if sup is not None else {}

    def cancel_producer(
        self,
        instance: str,
        *,
        cause: str = "external",
        caller: str | None = None,
    ) -> dict[str, Any] | None:
        sup: ProducerSupervisor | None = getattr(self, "_supervisor", None)
        if sup is None:
            raise RuntimeError("cancel_producer called before Runtime.run/.resume; no live state")
        return sup.cancel_producer(instance, cause=cause, caller=caller)

    def inject_event(self, event: object) -> None:
        external = ExternalEvent(event, "inject")
        emission = ExternalEmission(external.kind, external.validate())
        bus = getattr(self, "_bus", None)
        if bus is None:
            raise RuntimeError("inject_event called before Runtime.run/.resume; no live state")
        bus.inbox.put_nowait(emission)
