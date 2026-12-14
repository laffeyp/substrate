# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Runtime: run lifecycle, the writer loop, Producer tasks, termination (technical §6, §7).

One asyncio event loop. Exactly one writer driving the append cycle; N Producer tasks
that emit by submitting to a credit-gated inbox (the credit pool = the admission bound;
control/lifecycle messages bypass credits, so a full admission queue cannot starve them
— technical §6.1). The Bus (substrate.bus.Bus) is the single writer: it owns
admission, submission, the writer loop, the sequence counter and the six-step append
cycle. The ProducerSupervisor (substrate.runtime.producer_supervisor.ProducerSupervisor) owns the
Producer tasks, their wall-clock and event-count budgets, and cancellation. The Runtime
owns the run lifecycle, locking, and termination; it constructs the Bus and the supervisor,
wires them together, delegates each event to the Bus and each cancellation to the supervisor.

The run's outcome and identity fields — the lifecycle `_phase` (a RunPhase enum, no ad-hoc
booleans), `_record_closed`, `_kernel_error`, the last/final-event pointers, the `_run_id`
and `_replay_ceiling` — live on the Runtime (
dissolved the former per-run state bag onto its deciders; the admission/sequencing/cycle/firing
state went to the Bus). They are established in `_drive`; `_established` marks the point past
which they are live, the same sentinel the old `st is None` check served. How the run ends — the
TerminationPolicy consultation, the stuck-quiescent guard, the kernel-error frame and the
finalisation payload — is the `RunTerminator`'s (`run_terminator.py`), on `Runtime.terminator`.
"""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Any

from ulid import ULID

from .._support.limits import BUDGET_US, HYSTERESIS_K
from .._support.kinds import RUN_STARTED, RunStatus
from .external_event import ExternalEvent
from .._support.errors import FsyncError, describe_error
from ..record import locking
from ..record.record_reader import hot_segment, recover_and_read, recover_open_segment
from ..record.record_writer import FsyncPolicy, Interval, RecordWriter
from ..record.sidecar import DiagnosticSidecar, WriterStatsSidecar
from ..event import Event
from .._support.kinds import RunPhase
from ..bus import Bus
from .payload_resolution import Lifecycle
from .run_manifest import run_manifest
from .run_result import CURRENT_RUNTIME, RunResult
from .run_start import fold_views, opening_frames, restore_run
from .run_terminator import RunTerminator
from .producer_supervisor import ProducerSupervisor
from ..topology.registration import Registrable, Registration, RegistrationError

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
        self._replay_ceiling: str = "3a"
        self._record_closed = False
        self._kernel_error: str | None = None
        self._last_event: Event | None = None
        self._final_event: Event | None = None

    async def run(self, topology: Registrable, *, name: str | None = None) -> RunResult:
        self._run_name = name
        return await self._drive(topology, resume_event=None)

    async def resume(self, topology: Registrable, *, resume_event: Any) -> RunResult:
        if not self._persistent:
            raise RegistrationError(
                "resume requires persistent=True: only a persistent-bus run can pause and "
                "resume across processes (F-TERM-3 / F-PERS-2)."
            )
        ExternalEvent(resume_event, "resume").refuse_reserved()
        return await self._drive(topology, resume_event=resume_event)

    async def _drive(self, topology: Registrable, *, resume_event: Any) -> RunResult:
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
                self._resume_bootstrap(reg, resume_event)
            else:
                self._bootstrap(reg)
            self._flush_scheduled()
            await self._bus.run_writer_loop()
        except FsyncError:
            if self._established:
                self._phase = RunPhase.FAILED
                self._record_closed = True
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            if self._established:
                self._phase = RunPhase.FAILED
                self._kernel_error = describe_error(exc)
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

    def _bootstrap(self, reg: Registration) -> None:
        manifest = run_manifest(
            reg,
            run_id=self._run_id,
            name=getattr(self, "_run_name", None),
            termination_name=self._termination.name,
            fsync=self._fsync,
            admission=self._admission_bound,
            budget_us=self._budget_us,
            hysteresis_k=self._hysteresis_k,
            replay_ceiling=self._replay_ceiling,
        )
        for frame in opening_frames(self._record, manifest, reg.initials):
            self._bus.process_event(Lifecycle(frame.kind, frame.payload))
            if frame.scheduled is not None:
                self._bus.scheduled.append(frame.scheduled)

    def _resume_bootstrap(self, reg: Registration, resume_event: Any) -> None:
        bus = self._bus
        restored = restore_run(self._resume_envelopes)
        fold_views(self._resume_envelopes, reg.views)
        bus.next_seq = restored.next_seq
        if restored.finalised:
            manifest = run_manifest(
                reg,
                run_id=self._run_id,
                name=restored.name,
                termination_name=self._termination.name,
                fsync=self._fsync,
                admission=self._admission_bound,
                budget_us=self._budget_us,
                hysteresis_k=self._hysteresis_k,
                replay_ceiling=self._replay_ceiling,
                previous_run_id=restored.run_id,
            )
            bus.process_event(Lifecycle(RUN_STARTED, manifest))
        else:
            if restored.run_id is not None:
                self._run_id = restored.run_id
            bus.counts.update(restored.counts)
            bus.started_total = restored.started_total
            bus.ended_total = restored.ended_total
        external = ExternalEvent(resume_event, "resume")
        kind = external.kind
        payload = external.canonicalise().builtins
        self._bus.process_event(Lifecycle(kind, payload))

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

    def inject_event(self, event: Any) -> None:
        external = ExternalEvent(event, "inject")
        payload = external.validate().builtins
        kind = external.kind
        bus = getattr(self, "_bus", None)
        if bus is None:
            raise RuntimeError("inject_event called before Runtime.run/.resume; no live state")
        bus.inbox.put_nowait(Lifecycle(kind, payload))
