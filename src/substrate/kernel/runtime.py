# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Runtime: run lifecycle, the writer loop, Producer tasks, termination (technical §6, §7).

One asyncio event loop. Exactly one writer driving the append cycle; N Producer tasks
that emit by submitting to a credit-gated inbox (the credit pool = the admission bound;
control/lifecycle messages bypass credits, so a full admission queue cannot starve them
— technical §6.1). The Bus (substrate.kernel.bus.Bus) is the single writer: it owns
admission, submission, the writer loop, the sequence counter and the six-step append
cycle. The ProducerSupervisor (substrate.kernel.supervisor.ProducerSupervisor) owns the
Producer tasks, their wall-clock and event-count budgets, and cancellation. The Runtime
owns the run lifecycle, locking, and termination; it constructs the Bus and the supervisor,
wires them together, delegates each event to the Bus and each cancellation to the supervisor.

The run's outcome and identity fields — the lifecycle `_phase` (a RunPhase enum, no ad-hoc
booleans), `_record_closed`, `_kernel_error`, the last/final-event pointers, the
finalisation payload, the `_run_id` and `_replay_ceiling` — live on the Runtime (card 372
dissolved the former per-run state bag onto its deciders; the admission/sequencing/cycle/firing
state went to the Bus). They are established in `_drive`; `_established` marks the point past
which they are live, the same sentinel the old `st is None` check served.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import msgspec
from msgspec import Struct
from ulid import ULID

from ..constants import (
    BLOB_THRESHOLD_BYTES,
    BUDGET_US,
    HYSTERESIS_K,
    INITIAL_TRIGGER_ID,
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    RunFailureReason,
    RunStatus,
    is_reserved,
)
from ..encoding import to_canonical_builtins, try_canonical
from ..errors import FsyncError, describe_error
from ..record import locking
from ..record.record import (
    FsyncPolicy,
    Interval,
    RecordWriter,
    hot_segment,
    recover_and_read,
    recover_open_segment,
)
from ..record.sidecar import DiagnosticSidecar, WriterStatsSidecar
from ..types import Event
from .policies import Decision, TermContext, quiescence
from .runstate import RunPhase
from .bus import Bus, _Lifecycle, build_envelope
from .supervisor import ProducerSupervisor
from .topology import Registration, RegistrationError, TopologyBuilder

_QUIESCENCE_POLL_S = 0.01  # writer idle-poll for the quiescence check


class RunResult(Struct, frozen=True):
    """What `Runtime.run()` / `.resume()` returns: the run's outcome and where its record lives.

    `status` is "finalised" (reached a terminal), "paused" (halted on pause-await-input,
    resumable), or "failed". `record_root` is the on-disk run record — the canonical account;
    `final_event` is the last bus event (or None); `finalisation_payload` is the optional output
    a TerminationPolicy attached at finalise. `run_id` survives across a resume."""

    run_id: str
    record_root: str
    status: RunStatus  # FINALISED, PAUSED or FAILED
    final_event: Event | None
    elapsed_seconds: float
    finalisation_payload: Any | None


# Process-global map of record_root → live Runtime, populated when a run
# opens the record for append and cleared when the run finalises. Peer to
# `SessionRegistry._running_handles` on the daemon side: the daemon holds
# handles to session-level runtimes it started; this map lets ANY caller
# on the same process reach a runtime by its record path — most importantly,
# the parent's daemon reaching a delegate child's runtime for a descent-
# scope interrupt. The child spawns on the tool producer's worker thread
# via `asyncio.run(Runtime(child_root).run(...))`; the child's `_drive`
# registers itself here on start and unregisters in the finally block,
# so the child's runtime is reachable exactly while it is alive.
_ACTIVE_RUNTIMES_BY_RECORD_ROOT: dict[str, "Runtime"] = {}


def _root_key(record_root: str | Path) -> str:
    """The map's key for a record root: the resolved absolute path, so a relative and an absolute
    spelling of one root find the same runtime (lens audit F018)."""
    return str(Path(record_root).resolve())


# ContextVar set at _drive entry; readable from any coroutine or worker
# thread the runtime spawns. Phase 8 item 8 uses this so a tool body
# running in `asyncio.to_thread` can emit `ToolProgress` mid-execution
# without threading a runtime handle through every producer-body layer.
# asyncio.to_thread copies the caller's context, so a body called via
# `await asyncio.to_thread(entry.run, args)` reads the same value set
# on the coroutine that started the thread.
import contextvars  # noqa: E402  # kept adjacent to the ContextVar definition

_CURRENT_RUNTIME: contextvars.ContextVar["Runtime | None"] = contextvars.ContextVar(
    "substrate._CURRENT_RUNTIME", default=None
)


def find_active_runtime(record_root: str | Path) -> "Runtime | None":
    """Return the live Runtime for `record_root`, or `None` when no run is
    active at that path in this process. Reads are lock-free (Python's GIL
    covers the dict access); callers cross-thread should NOT cache the
    reference — a run that has just finalised will be unregistered from
    the map even if the caller still holds the object."""
    return _ACTIVE_RUNTIMES_BY_RECORD_ROOT.get(_root_key(record_root))


def current_record_root() -> Path | None:
    """The record of the run the calling code executes in, or None outside a run (K268).

    A Producer reads seqs of its own record by a ticket that names only the range
    (`api.read_range`): the ticket is recorded, and a recorded path would make the record's bytes
    depend on where the record sits. Set for every coroutine and worker thread of the run, like
    `_CURRENT_RUNTIME`.
    """
    runtime = _CURRENT_RUNTIME.get()
    return runtime._record_root if runtime is not None else None


class Runtime:
    """Executes one topology and produces one run record (single-use)."""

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
        # Populated at `_drive` entry with the loop the run is on. Read by
        # cross-thread daemon callers (SessionRegistry.interrupt with
        # record_root=<child>) that need to schedule closures via
        # loop.call_soon_threadsafe on the CHILD's loop rather than the
        # parent's. `None` before a run and after finalisation.
        self._loop: asyncio.AbstractEventLoop | None = None
        self._admission_bound = admission
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        # Off-bus sidecars (§3.8 / §6.4). Both default OFF; enabling either MUST leave the
        # bus log bit-identical (conformance check 14) — guaranteed because the sidecar
        # sinks are fed off-cycle and are simply absent (never called) when disabled.
        self._writer_stats = writer_stats
        self._diagnostics = diagnostics
        self._used = False
        # The run's outcome and identity fields (card 372, dissolved off the per-run state bag). Defaulted
        # here so they always exist; `_drive` sets the live values and flips `_established`,
        # the sentinel that replaces the old `st is None` check (a setup failure before the
        # run is established leaves `_established` False, so the return reports FAILED and the
        # kernel-error path is skipped). `_phase` gates nothing until `_loop` is set, so its
        # RUNNING default is inert before a run (`is_running()` checks `_loop` first).
        self._established = False
        self._phase: RunPhase = RunPhase.RUNNING
        self._run_id: str = ""
        self._replay_ceiling: str = "3a"
        self._record_closed = False
        self._kernel_error: str | None = None
        self._last_event: Event | None = None
        self._final_event: Event | None = None
        self._final_payload: Any | None = None

    async def run(
        self, topology: Callable[[TopologyBuilder], None], *, name: str | None = None
    ) -> RunResult:
        """Run a topology to a fresh run record. Opens at seq 0 with substrate.RunStarted.

        `name` (optional) is recorded as RunStarted.payload.name: which topology or application
        this record is. The structure is already in payload.topology, but nothing named it, so
        record catalogs could not filter by topology (UI sprint 097). Omitted, the payload is
        unchanged, so existing records and bundled fixtures stay byte-identical."""
        self._run_name = name
        return await self._drive(topology, resume_event=None)

    async def resume(
        self, topology: Callable[[TopologyBuilder], None], *, resume_event: Any
    ) -> RunResult:
        """Resume a PAUSED persistent-bus run at its existing record (F-TERM-3 / F-PERS-2).

        Reattaches to the persisted bus (re-acquires the flock, opens the EXISTING record for
        append, restores next_seq + the registered Views from the log tail), then appends the
        external `resume_event` — an application event the resume Trigger subscribes to — so
        the resume Trigger fires the continuation Producer; the run continues to its next
        terminal. Seq continues the same sequence; the manifest updates. The topology is taken
        fresh (the same registration the original run used), pointed at the existing root.

        Persistent mode is required: a paused run must survive on a named persistent root under
        the exclusive lock. `resume_event` is an application event Struct. It is NOT
        schema-typed-validated the way a Producer EMISSION is (an external injection routes
        through the lifecycle-append path with a `<kind>@1` schema string — there is no
        registered producer_kind to validate it against); it IS canonical-checked (§4.2
        whitelist; a non-canonical resume_event raises) and reserved-kind-refused (a
        `substrate.*` kind is rejected so it cannot forge a lifecycle frame).

        TERMINATION CONSTRAINT (footgun): a resumable run MUST finalise on a PROCESS-LOCAL
        condition — quiescence (`quiescence`) or a threshold over event counts —
        NOT `all_completed`. `all_completed` compares restored started/ended COUNTS, but a pause
        trips while the emitting Producer is still inflight, so its ProducerStarted has no
        durable end across the pause: on resume `started > ended` and `completed >= started` can
        never be met. resume() warns loudly if the topology's terminal cannot be satisfied on
        process-local state (rather than hanging silently)."""
        if not self._persistent:
            raise RegistrationError(
                "resume requires persistent=True: only a persistent-bus run can pause and "
                "resume across processes (F-TERM-3 / F-PERS-2)."
            )
        # Config-time refusal (BEFORE the lock/record are taken, like an arg error): the resume
        # event must be an APPLICATION event, never a reserved substrate.* kind — a reserved
        # kind would forge a lifecycle frame. Propagated as RegistrationError, not a failed run.
        if is_reserved(type(resume_event).__name__):
            raise RegistrationError(
                f"resume_event kind {type(resume_event).__name__!r} uses the reserved "
                f"'substrate.' namespace; the resume event must be an application event a "
                f"resume Trigger subscribes to."
            )
        return await self._drive(topology, resume_event=resume_event)

    async def _drive(
        self, topology: Callable[[TopologyBuilder], None], *, resume_event: Any
    ) -> RunResult:
        if self._used:
            raise RuntimeError("RuntimeAlreadyUsedError: a Runtime is single-use")
        self._used = True
        resuming = resume_event is not None
        started = time.monotonic()

        builder = TopologyBuilder()
        topology(builder)
        reg = builder.build()
        self._reg = reg
        self._termination = reg.termination or quiescence()

        lock_fd: int | None = None
        record: RecordWriter | None = None
        self._diag = None  # set after the record exists; None-safe in the finally
        self._stats = None

        # Pre-run SETUP — the lock and the record writer — happens BEFORE the run try and
        # PROPAGATES on failure (a config-time / setup refusal, NOT a failed run): a caller
        # can then distinguish "never started" (setup raised) from "started and failed"
        # (status="failed" with a record on disk). BusLockedError/UnsupportedPlatformError
        # (lock) and an OSError (record-root creation) both propagate. If the record writer
        # fails after the lock was taken, the lock is released before re-raising — no fd
        # leak / self-deadlock.
        if self._persistent:
            lock_fd = locking.acquire_lock(self._record_root, start_time=time.time())
        # Recover an existing record's torn tail (writer-side, §3.3) before reopening for append, so
        # we continue from the last complete frame. On resume this is always needed; for a FRESH run
        # aimed at a root that already holds a crash-torn open segment (operator error / a reused
        # persistent root), recover too — otherwise new frames append AFTER the torn bytes, embedding
        # a permanently-corrupt line. recover_open_segment is non-destructive of good frames.
        # A resume reads the record back in the same pass (`recover_and_read`), and folds that
        # list in `_resume_bootstrap` instead of reading it a second time.
        self._resume_envelopes: list[dict[str, Any]] = []
        if resuming:
            self._resume_envelopes = recover_and_read(self._record_root, resolve_blobs=True)
        elif self._record_root.exists() and hot_segment(self._record_root) is not None:
            recover_open_segment(self._record_root)
        try:
            record = RecordWriter(self._record_root, fsync=self._fsync, resume=resuming)
        except BaseException:
            if lock_fd is not None:
                locking.release_lock(lock_fd)
            raise
        self._record = record
        # Off-bus sidecars (created only when enabled; absent => never fed => bus
        # bit-identical, check 14). Live for the run; flushed off-cycle and at close.
        self._diag = DiagnosticSidecar(self._record_root) if self._diagnostics else None
        self._stats = WriterStatsSidecar(self._record_root) if self._writer_stats else None
        try:
            # Establish the run's outcome / identity fields (card 372: formerly a per-run state bag).
            # `_established` flips here, at the point the old `self._st = st` sat — it is the
            # sentinel the finally and the return read. The replay ceiling is 3b only when a
            # wall-clock cooldown is registered; `_phase` stays RUNNING.
            self._run_id = str(ULID())
            self._replay_ceiling = "3b" if reg.has_wall_clock_cooldown else "3a"
            self._established = True
            _ctx_token = _CURRENT_RUNTIME.set(self)
            # The Bus owns the admission / sequencing / cycle / firing state; it reads the
            # run's phase and last/final-event pointers back through its Runtime reference.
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
            # The supervisor owns the Producer tasks, their budgets and cancellation; it reads
            # the Bus for the admission inbox, the schedule queue and the in-flight count, and
            # submits a Producer's emissions through the Bus. Built after the Bus.
            self._supervisor = ProducerSupervisor(reg, self._bus)
            # Publish this runtime (and attach the live loop) only now the Bus and supervisor
            # exist, so a cross-thread daemon call that finds it — Phase 8 item 9 descent-scope
            # interrupt — or a test polling `is_running()` sees the inject/cancel paths ready.
            # The attached loop is the liveness signal (`is_running()` reads it); it is cleared
            # in the finally, so a paused or finalised run reads as not-live.
            self._loop = asyncio.get_running_loop()
            _ACTIVE_RUNTIMES_BY_RECORD_ROOT[_root_key(self._record_root)] = self
            if resuming:
                self._resume_bootstrap(reg, resume_event)
            else:
                self._bootstrap(reg)
            self._flush_scheduled()
            await self._bus._writer_loop()
        except FsyncError:
            # fsyncgate (§5.2): the medium is untrustworthy. The writer MUST NOT append
            # RunFinalised; the torn tail (absence of RunFinalised) is the correct encoding
            # of medium failure. The record is already closed by _do_fsync.
            if self._established:
                self._phase = RunPhase.FAILED
                self._record_closed = True  # _do_fsync already closed the fd; do not re-close
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            # The writer itself raised (a kernel bug, §6.3 "the writer itself raises"). The
            # run did not finalise normally; record the kernel error on the log if the record
            # exists and is still open, so the failure is not silent.
            if self._established:
                self._phase = RunPhase.FAILED
                self._kernel_error = describe_error(exc)
                self._try_record_kernel_error(exc)
        finally:
            # Cancellation + record close + lock release ALWAYS run, even if the writer
            # raised — tasks must not leak, the record must be finalised, the lock freed.
            # The supervisor owns the tasks; it exists only after the Bus was built, so a
            # setup failure before that point leaves nothing to cancel.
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
                    # A close-time fsync failure is itself the §5.2 path: no clean
                    # finalisation. Surface as a failed run rather than re-raising.
                    if self._established:
                        self._phase = RunPhase.FAILED
            # Flush off-bus sidecars (never coupled to the bus writer; bus already closed).
            # A sidecar flush failure (e.g. disk full) must NOT turn an already-finalised bus
            # into an exception at the API boundary, nor block the lock release — the bus is
            # the record, the sidecars are advisory. Swallow with the run outcome intact.
            for sink in (self._diag, self._stats):
                if sink is not None:
                    try:
                        sink.flush()
                    except OSError:
                        pass
            if lock_fd is not None:
                locking.release_lock(lock_fd)
            # Unpublish under the record_root ONLY when the entry still
            # points at this runtime — a re-entrant call at the same
            # record_root would have overwritten it, and clobbering that
            # entry here would strand the live re-entrant handle.
            _key = _root_key(self._record_root)
            if _ACTIVE_RUNTIMES_BY_RECORD_ROOT.get(_key) is self:
                del _ACTIVE_RUNTIMES_BY_RECORD_ROOT[_key]
            self._loop = None
            try:
                _CURRENT_RUNTIME.reset(_ctx_token)
            except (LookupError, NameError):
                # ctx_token may not exist if we hit the try before it was set;
                # NameError guards that path. The `except LookupError` covers
                # a reset from a different Context than the one that set it
                # (e.g. run() called from inside a spawned task).
                pass

        status = self._status()
        return RunResult(
            run_id=self._run_id if self._established else "",
            record_root=str(self._record_root),
            status=status,
            final_event=self._final_event if self._established else None,
            elapsed_seconds=time.monotonic() - started,
            finalisation_payload=self._final_payload if self._established else None,
        )

    def _status(self) -> RunStatus:
        if not self._established or self._phase is RunPhase.FAILED:
            return RunStatus.FAILED
        if self._phase is RunPhase.PAUSED:
            return RunStatus.PAUSED
        return RunStatus.FINALISED

    def _try_record_kernel_error(self, exc: Exception) -> None:
        """On a writer-internal raise (§6.3 "the writer itself raises"), record the failure
        on the log through the one append path if the cycle, record and state exist and the
        record is still open — so a kernel bug is not silent. Best-effort: a further failure
        here is swallowed (the run is already failing; the finally will still close the record).
        Guards on `_bus` as well as `_established`/`_record`: the append path is a Bus method,
        so a failure before the Bus is constructed (no user code or I/O runs in that window) has
        no seq to assign and records nothing — the finally still closes the record."""
        record = getattr(self, "_record", None)
        bus = getattr(self, "_bus", None)
        if not self._established or record is None or bus is None or self._record_closed:
            return
        try:
            bus._append(  # the one append path assigns the seq and advances next_seq
                RUN_FINALISED,
                f"{RUN_FINALISED}@1",
                None,
                {
                    "reason": RunFailureReason.KERNEL_ERROR,
                    "error": describe_error(exc),
                },
            )
        except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
            pass  # already failing; do not mask the original error or block the finally

    def _fail_stuck_quiescent(self) -> None:
        """The run is fully quiescent yet the TerminationPolicy will not finalise — it can never
        finalise (no inflight work and, with logical cooldowns, no event can ever arrive), so it
        would otherwise hang forever. Turn that silent hang into a LOUD signal: record a
        RunFinalised with reason "stuck_quiescent" naming the policy (citable on the log) and
        fail the run. The canonical cause is a RESUMABLE run whose terminal is all_completed —
        the pause leaves a Producer's start without a durable end, so restored started>ended and
        completed>=started is unmeetable; the fix is a process-local terminal (quiescence /
        threshold). (Nothing consequential is silent — product §1.)"""
        policy = self._termination.name
        msg = (
            f"RunStuckQuiescent: the run went quiescent (no inflight Producers, no queued or "
            f"control work) but TerminationPolicy {policy!r} returned CONTINUE, so it can never "
            f"finalise. A resumable run MUST finalise on a PROCESS-LOCAL condition (quiescence "
            f"or a count threshold), not all_completed — see Runtime.resume / pause_await_input."
        )
        self._kernel_error = msg
        if not self._record_closed:
            try:
                self._bus._append(  # the one append path assigns the seq and advances next_seq
                    RUN_FINALISED,
                    f"{RUN_FINALISED}@1",
                    None,
                    {
                        "reason": RunFailureReason.STUCK_QUIESCENT,
                        "policy": policy,
                        "error": msg,
                    },
                )
            except Exception:  # noqa: BLE001, S110 — the writer boundary: a failure in user code or the record is recorded, never a crash
                pass  # best-effort; the finally still closes the record
        self._phase = RunPhase.FAILED

    # ── bootstrap ────────────────────────────────────────────────────────────--
    def _bootstrap(self, reg: Registration) -> None:
        self._bus.cycle(_Lifecycle(RUN_STARTED, self._manifest(reg)))  # seq 0
        for init in reg.initials:
            instance = str(ULID())
            # Guard initial-input canonicalization: a non-canonical initial input becomes a
            # recorded InputBuildFailed (no Producer starts) rather than crashing the writer at
            # startup. K267: the recorded input, its hash and the Producer's copy come from one
            # canonical byte string.
            try:
                input_fields, input_hash, producer_input = self._bus._producer_input(init.input)
            except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
                self._bus.cycle(
                    _Lifecycle(
                        INPUT_BUILD_FAILED,
                        {
                            "trigger_id": INITIAL_TRIGGER_ID,
                            "firing_key": INITIAL_TRIGGER_ID,
                            "error": describe_error(exc),
                        },
                    )
                )
                continue
            self._bus.cycle(
                _Lifecycle(
                    TRIGGER_FIRED,
                    {
                        "trigger_id": INITIAL_TRIGGER_ID,
                        "firing_key": INITIAL_TRIGGER_ID,
                        "factory": init.kind,
                        "instance": instance,
                        **input_fields,
                        "input_sha256": input_hash,
                    },
                )
            )
            self._bus.scheduled.append((init.kind, producer_input, instance, None))

    def _resume_bootstrap(self, reg: Registration, resume_event: Any) -> None:
        """Resume entry (F-TERM-3): restore state from the existing record, then inject the
        external resume event so the resume Trigger fires the continuation. No fresh
        RunStarted — the run is CONTINUING, not opening; seq continues the existing sequence."""
        bus = self._bus
        # 1) Restore from the log tail: next_seq (seq continuity), the registered Views (folded
        #    Level-1 over the existing record so the resume Trigger's predicate/input_builder
        #    see correct as-of state), and the kind counts + started/ended totals the
        #    TerminationPolicy reads. The counts and seq counter live on the Bus; the run_id on
        #    the Runtime. Views are deterministic Level-1 projections (kernel §4).
        max_seq = -1
        # Sprint 095: Views fold the payload, not its Claim Check (resolved by recover_and_read).
        for env in self._resume_envelopes:
            seq = int(env.get("seq", -1))
            max_seq = max(max_seq, seq)
            kind = str(env.get("kind", ""))
            if kind == RUN_STARTED:
                # restore the ORIGINAL run_id so the resumed manifest/RunResult keep the run's
                # identity (the freshly-minted run_id established in _drive is discarded).
                rid = env.get("payload", {})
                if isinstance(rid, dict) and isinstance(rid.get("run_id"), str):
                    self._run_id = rid["run_id"]
            bus.counts[kind] = bus.counts.get(kind, 0) + 1
            if kind == PRODUCER_STARTED:
                bus.started_total += 1
            elif kind in (
                PRODUCER_COMPLETED,
                PRODUCER_FAILED,
                PRODUCER_CANCELLED,
            ):
                bus.ended_total += 1
            for vname, view in reg.views.items():
                event = Event.from_envelope(env)
                if view.subscription.matches(event):
                    view.update(event)
        bus.next_seq = max_seq + 1  # resumed appends continue the SAME seq sequence
        # 2) Inject the external resume event onto the bus (producer=null — it is externally
        #    supplied, not Producer-emitted). It is canonicalized + validated here; the resume
        #    Trigger (subscribed to its kind) fires the continuation Producer in the cycle.
        kind = type(resume_event).__name__  # reserved-kind already refused in resume()
        try:
            payload = to_canonical_builtins(resume_event)
        except Exception as exc:
            raise RegistrationError(
                f"resume_event is not canonical: {describe_error(exc)}"
            ) from exc
        self._bus.cycle(_Lifecycle(kind, payload))  # appends with producer=null; fires triggers

    def _manifest(self, reg: Registration) -> dict[str, Any]:
        def _no_desc(obj: Any) -> Any:
            # Drop `description` from the embedded JSON schemas. It carries the Struct's docstring,
            # which is prose, not part of the structural contract the manifest pins (types / required
            # / schema_version). It is also NON-DETERMINISTIC ACROSS PYTHON VERSIONS: CPython 3.13+
            # dedents docstrings at compile time, so a multi-line Struct docstring serializes to
            # different bytes on 3.13/3.14 vs 3.12 — which stranded three bundled topologies' committed
            # records cross-version (RunStarted divergence, CI red on the py3.13/3.14 matrix cells).
            # Stripping it makes the manifest depend only on structure, byte-identical across versions.
            if isinstance(obj, dict):
                return {k: _no_desc(v) for k, v in obj.items() if k != "description"}
            if isinstance(obj, list):
                return [_no_desc(x) for x in obj]
            return obj

        producer_kinds = []
        for pk in reg.producer_kinds.values():
            schemas = {
                name: _no_desc(msgspec.json.schema(t)) for name, (t, _v) in pk.schemas.items()
            }
            version = next(iter(pk.schemas.values()))[1] if pk.schemas else 1
            pk_entry: dict[str, Any] = {
                "kind": pk.kind,
                "schema_version": version,
                "schemas": schemas,
                # the author's determinism flag — load-bearing for the Level-3(a) replay
                # precondition (F-RPLY-1; replay._producer_kinds_deterministic).
                "deterministic": pk.deterministic,
                "fingerprint": {
                    "qualname": getattr(pk.factory, "__qualname__", repr(pk.factory)),
                    "author_version": pk.author_version,
                },
            }
            # composition export map (F-COMP-1 / §20): for an EMBEDDED-substrate kind, record
            # the {inner_kind -> outer_schema} map — DERIVED from the embedded substrate's OWN
            # map (the single source of truth), so the recorded boundary can never drift from
            # the map the translator uses. Absent for a non-embedded kind. Makes the boundary
            # observable in RunStarted (conformance check 7).
            if pk.export_map is not None:
                pk_entry["export_map"] = dict(pk.export_map)
            producer_kinds.append(pk_entry)
        named = getattr(self, "_run_name", None)
        return {
            "run_id": self._run_id,
            **({"name": named} if named is not None else {}),
            "topology": {
                "producer_kinds": producer_kinds,
                "triggers": [
                    {
                        "id": t.id,
                        "subscription": sorted(t.subscription.kinds),
                        "firing_policy": type(t.policy).__name__,
                        "starts": t.starts,
                    }
                    for t in reg.triggers
                ],
                "routes": [{"id": r.id, "slot": r.slot} for r in reg.routes],
                "views": sorted(reg.views),
                "policies": [self._termination.name],
                # topology-level union of every embedded kind's export map — a convenience
                # aggregate DERIVED from the per-kind producer_kinds[].export_map (the single
                # source); empty when the topology embeds no substrate. (Observability per
                # check 7; the authoritative per-kind maps are on the producer_kinds entries.)
                "exports": {
                    inner: outer
                    for pk in reg.producer_kinds.values()
                    if pk.export_map
                    for inner, outer in pk.export_map.items()
                },
            },
            "baseline": reg.baseline,
            "config": {
                "fsync": type(self._fsync).__name__,
                "admission": self._admission_bound,
                "budget_us": self._budget_us,
                "hysteresis_k": self._hysteresis_k,
                "replay_ceiling": self._replay_ceiling,
                # the signal-vocabulary version this record was written against — distinct
                # from a per-kind wire schema; lets replay/inspection self-describe (v0.2
                # added TriggerFired.instance/factory + input_blob).
                "vocab_version": VOCAB_VERSION,
            },
        }

    # ── producer tasks & the writer loop ─────────────────────────────────────--
    def _flush_scheduled(self) -> None:
        """Start every Producer the bootstrap/cycle queued on the Bus's scheduled list. The delegation
        seam for the writer loop (bus.py) and the bootstrap: the supervisor owns the tasks."""
        self._supervisor.flush_scheduled()

    def _consult_termination(self, event: Event | None, *, quiescent: bool) -> None:
        if self._phase is not RunPhase.RUNNING:
            return
        bus = self._bus
        ctx = TermContext(
            event=event,
            quiescent=quiescent,
            running=bus.inflight,
            started=bus.started_total,
            completed=bus.ended_total,
            counts=lambda k: bus.counts.get(k, 0),
        )
        decision = self._termination.decide(ctx)
        if decision is Decision.FINALISE_RUN:
            self._bus.cycle(
                _Lifecycle(
                    TERMINATION_MATCHED,
                    {"policy": self._termination.name, "decision": decision.value},
                )
            )
            # The policy may attach a final output payload (RunFinalised.finalisation_payload
            # → RunResult.finalisation_payload). Sanitize it: a non-canonical (or raising)
            # payload does not crash finalisation, but the drop is NOT silent — the reason is
            # recorded on the RunFinalised frame (nothing consequential is silent, product §1).
            payload: dict[str, Any] = {}
            fp: Any = None
            drop_reason: str | None = None
            try:
                fp = self._termination.finalisation_payload(ctx)
            except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
                drop_reason = f"finalisation callback raised: {describe_error(exc)}"
            if fp is not None and drop_reason is None:
                sc = try_canonical(fp)
                if sc.ok:
                    # Claim Check split (Sprint 095): the record carries the stub when
                    # oversized; RunResult carries the payload. Sprint 092a changed
                    # _maybe_offload to return (disk, memory) and missed this caller,
                    # which stored the 2-tuple itself (test_robustness caught it).
                    disk_payload, memory_payload = self._bus._maybe_offload(sc)
                    payload["finalisation_payload"] = disk_payload
                    self._final_payload = memory_payload
                else:
                    drop_reason = f"finalisation payload not canonical: {sc.reason} at {sc.at_path}"
            if drop_reason is not None:
                payload["finalisation_payload_dropped"] = drop_reason
            self._bus.cycle(_Lifecycle(RUN_FINALISED, payload))
            # A view-failure mid-cascade may already have set FAILED; do not override it.
            if self._phase is RunPhase.RUNNING:
                self._phase = RunPhase.FINALISED
        elif decision is Decision.PAUSE_AWAIT_INPUT:
            self._bus.cycle(
                _Lifecycle(
                    TERMINATION_MATCHED,
                    {
                        "policy": self._termination.name,
                        "decision": decision.value,
                        "resume_condition": self._termination.resume_condition,
                    },
                )
            )
            self._phase = RunPhase.PAUSED
        elif decision is Decision.CANCEL_OTHERS:
            self._supervisor.cancel_others(event, self._termination.name)

    @property
    def loop(self) -> asyncio.AbstractEventLoop | None:
        """The event loop this run drives while it is live, and `None` before the run starts
        and after it ends. A cross-thread caller schedules onto a live run through it
        (`runtime.loop.call_soon_threadsafe(...)`); the topology call sites that need the run's
        loop — the held-session inject (runs/hold.py), the tool-loop progress post
        (tool_loop/__init__.py) and the child-runtime descent interrupt (session_registry.py) —
        read it here instead of reaching the private `_loop` attribute."""
        return self._loop

    def is_running(self) -> bool:
        """True while this run is live and still RUNNING — not before it starts, not once it has
        paused, finalised or failed. The daemon's guard before injecting an application event
        onto a live turn (session_registry.append_event): it replaces the former reach into the
        run's private `_st.phase`. Liveness is keyed on the attached loop (set in `_drive`,
        cleared in its finally), so a paused or finalised run — whose loop is gone though its
        phase lingers — reads as not-running."""
        return self._loop is not None and self._phase is RunPhase.RUNNING

    def live_instances(self) -> dict[str, str]:
        """instance_id -> producer kind for every live Producer, in schedule order; `{}` before a
        run starts. The daemon-facing cancel paths (session registry) and the interrupt tests
        read this instead of the supervisor's private maps (card 371 — Hide Delegate)."""
        sup: ProducerSupervisor | None = getattr(self, "_supervisor", None)
        return sup.live_instances() if sup is not None else {}

    def cancel_producer(
        self,
        instance: str,
        *,
        cause: str = "external",
        caller: str | None = None,
    ) -> dict[str, Any] | None:
        """Cancel one live Producer by instance id. Records `cause` and `caller` on
        the producer's `substrate.ProducerCancelled` envelope so the record carries
        who cancelled and why (v0.3 vocabulary extension).

        Returns the ProducerRef dict of the cancelled instance, or `None` if the
        instance is unknown / already completed. Never raises for "not found";
        interrupting an idle session is a no-op, not an error.

        Thread safety: call from the event-loop thread. From another thread use
        `loop.call_soon_threadsafe(runtime.cancel_producer, instance)`; Python's
        `asyncio.Task.cancel()` refuses cross-thread calls.

        Composition: replaces the shipped `cancel_producers(kind)` shape (sprint
        217c). A caller wanting kind-scoped batch cancels iterates
        `[cancel_producer(inst) for inst, k in runtime.live_instances().items() if k == kind]`.

        Delegates to the ProducerSupervisor, which owns the tasks and maps (card 371).
        """
        sup: ProducerSupervisor | None = getattr(self, "_supervisor", None)
        if sup is None:
            raise RuntimeError("cancel_producer called before Runtime.run/.resume; no live state")
        return sup.cancel_producer(instance, cause=cause, caller=caller)

    def inject_event(self, event: Any) -> None:
        """Inject an APPLICATION event onto a live run's inbox from OUTSIDE any Producer.

        Peer to `cancel_producer` for the daemon-facing surface. Where `cancel_producer`
        stops a live Producer, `inject_event` records an external decision on the run's
        record so triggers subscribed to its kind fire. The frame appends with
        `producer=null` (externally supplied, same as the resume path — see
        `_resume_bootstrap`). Seq continues the same sequence.

        Same discipline as `Runtime.resume`'s external-event surface: reserved-kind
        refused (a `substrate.*` kind would forge a lifecycle frame), payload
        canonicalized. The event is canonical-checked here, not schema-typed-validated
        the way a Producer EMISSION is (there is no registered producer_kind to
        validate an external injection against — same as `resume_event`).

        Thread safety: call from the event-loop thread. From another thread use
        `loop.call_soon_threadsafe(runtime.inject_event, event)`. The event lands on
        the inbox and the main loop cycles it on its next iteration; the caller
        cannot wait for the effect (fire-and-forget by design).

        Returns `None`. Raises `RegistrationError` on a reserved kind or a
        non-canonical payload. Raises `RuntimeError` if the run is not live.

        Not for lifecycle events. Lifecycle emissions (`substrate.ProducerStarted`,
        `substrate.ProducerCompleted`, `substrate.ProducerCancelled`,
        `substrate.ProducerFailed`, `substrate.RunStarted`, `substrate.RunFinalised`)
        are the runtime's — a caller cannot forge one.
        """
        # Config-time refusals BEFORE state consultation (same shape as
        # Runtime.resume): a reserved kind or a non-canonical payload is a
        # RegistrationError regardless of whether a run is live.
        kind = type(event).__name__
        if is_reserved(kind):
            raise RegistrationError(
                f"inject_event kind {kind!r} uses the reserved 'substrate.' namespace; "
                f"external injections must be APPLICATION events, never lifecycle frames."
            )
        try:
            payload = to_canonical_builtins(event)
        except Exception as exc:
            raise RegistrationError(
                f"inject_event event is not canonical: {describe_error(exc)}"
            ) from exc
        bus = getattr(self, "_bus", None)
        if bus is None:
            raise RuntimeError("inject_event called before Runtime.run/.resume; no live state")
        bus.inbox.put_nowait(_Lifecycle(kind, payload))


class RecordNotAtRestError(RuntimeError):
    """`append_at_rest` found no record, or a record whose last frame is not a pause
    (`substrate.TerminationMatched`, decision `pause-await-input`). A run is live there, its writer
    died mid-run, or it finalised; `substrate.RunFinalised` is terminal and no event follows it
    (vocabulary RUN-BOUNDARY), so none of them takes an at-rest append."""


def append_at_rest(record_root: str | Path, event: Any) -> int:
    """Append an APPLICATION event to a record whose run is paused, without resuming it. Returns
    the event's seq. Vocabulary v0.4, AT-REST APPEND.

    Peer to `Runtime.inject_event`, which appends to a LIVE run's record; a session between turns
    has no live run, and `Runtime.resume` would start one, since the event it appends is the one the
    resume Trigger subscribes to. This call starts nothing: no topology is built, no Trigger is
    evaluated, no Producer runs.

    Under the record's exclusive lock (so it cannot interleave with a run, and a live run makes it
    raise `BusLockedError`), it recovers a torn tail, reads the record, and appends two frames: the
    event, with `producer` null like every external event, and then a copy of the record's last
    frame, the pause, with the same payload, so the record still ends paused. Every reader that takes
    the last frame as the run's state (the registry's status scan, the graph projection's pause)
    reads the same state after the append as before it. A finalised record is refused: its
    `substrate.RunFinalised` is terminal. Seq continues the record's sequence; a
    payload over the blob threshold goes to the blob store, as an injected event's does.

    Same refusals as `inject_event`: a reserved `substrate.*` kind or a non-canonical payload
    raises `RegistrationError`, before the lock is taken. A record with no frames, or one not at
    rest, raises `RecordNotAtRestError` and is left unchanged.
    """
    kind = type(event).__name__
    if is_reserved(kind):
        raise RegistrationError(
            f"append_at_rest kind {kind!r} uses the reserved 'substrate.' namespace; "
            f"external appends must be APPLICATION events, never lifecycle frames."
        )
    sc = try_canonical(event)
    if not sc.ok:
        raise RegistrationError(
            f"append_at_rest event is not canonical: {sc.reason} at {sc.at_path}"
        )
    root = Path(record_root)
    if not root.exists() or hot_segment(root) is None:
        raise RecordNotAtRestError(f"no record at {root}")
    lock_fd = locking.acquire_lock(root, start_time=time.time())
    try:
        envelopes = recover_and_read(root, resolve_blobs=False)
        if not envelopes:
            raise RecordNotAtRestError(f"the record at {root} has no frames")
        last = envelopes[-1]
        last_kind = str(last.get("kind", ""))
        last_payload = last.get("payload")
        at_rest = (
            last_kind == TERMINATION_MATCHED
            and isinstance(last_payload, dict)
            and last_payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
        )
        if not at_rest:
            raise RecordNotAtRestError(f"the record at {root} ends with {last_kind!r}, not a pause")
        seq = int(last["seq"]) + 1
        record = RecordWriter(root, resume=True)
        try:
            if sc.nbytes <= BLOB_THRESHOLD_BYTES:
                disk_payload: Any = sc.builtins
            else:
                ref = record.put_blob(sc.raw_bytes)
                disk_payload = {"$blob": ref.sha256, "bytes": ref.bytes}
            # Outside any run, so no Bus and no next_seq — but the frame shape is the one every
            # append builds (the shared envelope constructor). Seq is taken from the record's tail.
            record.append(build_envelope(seq, kind, f"{kind}@1", None, time.time(), disk_payload))
            record.append(
                build_envelope(
                    seq + 1,
                    last_kind,
                    last.get("schema", f"{last_kind}@1"),
                    None,
                    time.time(),
                    last_payload,
                )
            )
        finally:
            record.close()
    finally:
        locking.release_lock(lock_fd)
    return seq
