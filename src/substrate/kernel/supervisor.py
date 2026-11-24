# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The ProducerSupervisor: the Producer tasks, their budgets, and cancellation.

Extracted from the Runtime (refactor stage 4, card 371). The supervisor owns the live
Producer tasks (`tasks`, `task_by_instance`), the maps that name each instance's kind and
parent (`kind_by_instance`, `parent_by_instance`), the cancel-reason annotations
(`cancel_reasons`), the per-instance began set, and the per-producer wall-clock and
event-count budget enforcement. It exposes `live_instances()` — the instance -> kind map
the session registry and the interrupt tests read to find a live model or tool — so no
caller outside the kernel reaches into the run's private state for it.

This is a behaviour-preserving extraction (Extract Class + Hide Delegate): every recorded
frame is byte-identical to the Runtime-owned version — the ProducerStarted/Completed
frames, the ProducerFailed budget block, and the ProducerCancelled cause are unchanged, and
budget enforcement and cancellation ordering are unchanged. Only the HOME of the supervision
state and jobs changed. The Runtime constructs one supervisor per run, wires it to the Bus,
and delegates to it; the Bus submits a Producer's emissions through `_submit_emission` and
starts scheduled Producers through the supervisor's `flush_scheduled`.
"""

from __future__ import annotations

import asyncio
from typing import Any

from ..constants import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    TERMINATION_MATCHED,
)
from ..errors import describe_error
from ..types import Event
from .bus import Bus, _Lifecycle
from .policies import Decision
from .runstate import RunState
from .topology import Registration

# Sprint 199a (SDD vocabulary-as-contract, fold): a `Budget.wall_seconds` breach adds a
# structured `budget_exceeded` block to the `ProducerFailed` payload. Downstream readers
# check `payload.get("budget_exceeded")`; the block carries the axis, limit, and reason as
# typed fields, not embedded in a string. The `error` string is a short human tag
# ("budget_exceeded"), not the discrimination signal. This closes KIT_DIARY 44 without
# minting a new reserved kind.
BUDGET_EXCEEDED_AXIS_WALL_SECONDS = "wall_seconds"
BUDGET_EXCEEDED_AXIS_EVENT_COUNTS = "event_counts"
BUDGET_EXCEEDED_ERROR_TAG = "budget_exceeded"


class _EventCapExceeded(Exception):
    """A Producer's next emission would pass its `Budget.event_counts` cap for that kind."""

    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason


class ProducerSupervisor:
    """Owns the live Producer tasks, their budgets, and cancellation for one run.

    Constructed once per `Runtime.run()`/`.resume()` call, after the Bus. Reads the shared
    per-run `RunState` for the admission inbox, the schedule queue and the in-flight count
    (fields that stay on `RunState`); owns the task set and the per-instance maps itself.
    """

    def __init__(self, reg: Registration, state: RunState, bus: Bus) -> None:
        self._reg = reg
        self._st = state
        self._bus = bus
        # Live Producer tasks and the per-instance maps the supervisor owns.
        self.tasks: set[asyncio.Task[None]] = set()
        # live Producer instance_id -> its task, so a cancel-others policy can spare the subject
        # and cancel the rest (kernel §8 cancel-others).
        self.task_by_instance: dict[str, asyncio.Task[None]] = {}
        # Reverse map: instance_id -> producer kind name. Populated alongside task_by_instance
        # in flush_scheduled; read by cancel bookkeeping to look up a task's kind, and exposed
        # as `live_instances()`.
        self.kind_by_instance: dict[str, str] = {}
        # instance_id -> its parent's instance id (None for a root), beside kind_by_instance, so
        # `cancel_producer` returns the real ProducerRef (lens audit F016).
        self.parent_by_instance: dict[str, str | None] = {}
        # instance_id -> {"cause": str, "caller": str | None}. Written synchronously by
        # `cancel_producer` and by the `cancel_others` policy path BEFORE the target task's
        # `task.cancel()` fires. Read by `_producer_task`'s CancelledError handler and threaded
        # into the `substrate.ProducerCancelled` payload so the record carries who cancelled the
        # producer and why (v0.3 vocabulary extension).
        self.cancel_reasons: dict[str, dict[str, Any]] = {}
        # K354: instances whose task body has begun. A task cancelled before its first step never
        # runs its body, so it writes neither ProducerStarted nor ProducerCancelled; its done
        # callback writes both, so the run's in-flight count falls and the run goes on.
        self.began: set[str] = set()

    def live_instances(self) -> dict[str, str]:
        """instance_id -> producer kind for every live Producer, in schedule (ascending) order.

        The query the session registry and the interrupt tests read to find a live model or
        tool. It returns the live map the run state held before the extraction; callers
        snapshot it with `list(...)` before iterating, as they did before.
        """
        return self.kind_by_instance

    # ── producer tasks ───────────────────────────────────────────────────────--
    def flush_scheduled(self) -> None:
        st = self._st
        while st.scheduled:
            kind, inp, instance, parent = st.scheduled.pop(0)
            st.inflight += 1
            task = asyncio.create_task(self._producer_task(kind, inp, instance, parent))
            self.tasks.add(task)
            self.task_by_instance[instance] = task
            self.kind_by_instance[instance] = kind
            self.parent_by_instance[instance] = parent

            def _done(
                t: asyncio.Task[None],
                inst: str = instance,
                ref: dict[str, Any] = {"kind": kind, "instance": instance, "parent": parent},  # noqa: B006 — one dict per task, bound at its creation
            ) -> None:
                # K354: cancelled before its first step, the body never ran: write the start and
                # the cancel it would have written, so `inflight` falls and the run goes on.
                if t.cancelled() and inst not in self.began:
                    cancel: dict[str, Any] = {"producer": ref}
                    reason = self.cancel_reasons.get(inst) or {}
                    if "cause" in reason:
                        cancel["cause"] = reason["cause"]
                    if reason.get("caller") is not None:
                        cancel["caller"] = reason["caller"]
                    st.inbox.put_nowait(_Lifecycle(PRODUCER_STARTED, {"producer": ref}))
                    st.inbox.put_nowait(_Lifecycle(PRODUCER_CANCELLED, cancel))
                self.began.discard(inst)
                self.tasks.discard(t)
                self.task_by_instance.pop(inst, None)
                self.kind_by_instance.pop(inst, None)
                self.parent_by_instance.pop(inst, None)
                self.cancel_reasons.pop(inst, None)

            task.add_done_callback(_done)

    async def _producer_task(self, kind: str, inp: Any, instance: str, parent: str | None) -> None:
        ref = {"kind": kind, "instance": instance, "parent": parent}
        inbox = self._st.inbox
        self.began.add(instance)
        inbox.put_nowait(_Lifecycle(PRODUCER_STARTED, {"producer": ref}))
        # Sprint 199 (roadmap v2 S1b fold-in): `Budget.wall_seconds` enforcement. If the
        # producer_kind declared a wall-clock cap, wrap the async-for consumer in
        # `asyncio.wait_for`. On timeout we synthesise the exception path — ProducerFailed
        # with a typed `error="budget_exceeded: wall_seconds=<limit>s: <reason>"` — so a
        # downstream reader inspecting the error prefix can distinguish a budget breach from
        # a producer bug. `Budget.event_counts` caps each event kind this instance emits: the
        # emission that would pass a cap is not submitted, and the Producer fails the same way
        # (axis "event_counts"; lens audit F024 — the cap was stored and only warned about).
        producer_kind = self._reg.producer_kinds[kind]
        budget = producer_kind.budget
        wall_cap = budget.wall_seconds if budget is not None else None
        count_caps = budget.event_counts if budget is not None and budget.event_counts else {}
        emitted: dict[str, int] = {}
        # The wall budget's own timer. `expired()` tells its firing apart from a TimeoutError the
        # Producer's code raised (a socket or urllib timeout): asyncio.TimeoutError IS TimeoutError
        # on 3.11+, and the old `assert wall_cap is not None` turned the second case into an
        # AssertionError that recorded nothing and left the run waiting forever (lens audit F014).
        wall_timer = asyncio.timeout(float(wall_cap.limit)) if wall_cap is not None else None
        try:
            start = producer_kind.factory()

            async def _consume() -> None:
                async for obj in start(inp):
                    cap = count_caps.get(type(obj).__name__)
                    if cap is not None:
                        n = emitted.get(type(obj).__name__, 0) + 1
                        if n > cap.limit:
                            raise _EventCapExceeded(type(obj).__name__, cap.limit, cap.reason)
                        emitted[type(obj).__name__] = n
                    await self._bus._submit_emission(ref, obj)

            if wall_timer is not None:
                async with wall_timer:
                    await _consume()
            else:
                await _consume()
            inbox.put_nowait(_Lifecycle(PRODUCER_COMPLETED, {"producer": ref}))
        except asyncio.CancelledError:
            # v0.3 vocabulary: ProducerCancelled payload carries `cause` and `caller`
            # when the cancel site set them. `cancel_producer` writes the annotation
            # synchronously before task.cancel() dispatches, so it is visible here.
            # `cancel_others` writes "cause": "policy". A CancelledError with no
            # entry in `cancel_reasons` (task-cascade on run teardown) leaves the
            # fields absent — additive, non-breaking for readers who key on `producer`.
            cancel_payload: dict[str, Any] = {"producer": ref}
            reason = self.cancel_reasons.get(instance)
            if reason is not None:
                if "cause" in reason:
                    cancel_payload["cause"] = reason["cause"]
                if reason.get("caller") is not None:
                    cancel_payload["caller"] = reason["caller"]
            inbox.put_nowait(_Lifecycle(PRODUCER_CANCELLED, cancel_payload))
            raise
        except TimeoutError as exc:
            if wall_cap is None or wall_timer is None or not wall_timer.expired():
                # The Producer's own code timed out: an ordinary failure, not a budget breach.
                inbox.put_nowait(
                    _Lifecycle(PRODUCER_FAILED, {"producer": ref, "error": describe_error(exc)})
                )
                return
            payload: dict[str, Any] = {
                "producer": ref,
                "error": BUDGET_EXCEEDED_ERROR_TAG,
                "budget_exceeded": {
                    "axis": BUDGET_EXCEEDED_AXIS_WALL_SECONDS,
                    "limit": float(wall_cap.limit),
                    "reason": wall_cap.reason,
                },
            }
            inbox.put_nowait(_Lifecycle(PRODUCER_FAILED, payload))
        except _EventCapExceeded as cap_exc:
            payload = {
                "producer": ref,
                "error": BUDGET_EXCEEDED_ERROR_TAG,
                "budget_exceeded": {
                    "axis": BUDGET_EXCEEDED_AXIS_EVENT_COUNTS,
                    "kind": cap_exc.event_kind,
                    "limit": cap_exc.limit,
                    "reason": cap_exc.reason,
                },
            }
            inbox.put_nowait(_Lifecycle(PRODUCER_FAILED, payload))
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            payload = {"producer": ref, "error": describe_error(exc)}
            # Composition (§20): an embedded substrate's inner-run failure surfaces as ONE
            # outer ProducerFailed carrying the inner run_id (the exception carries it).
            inner = getattr(exc, "inner_run_id", None)
            if isinstance(inner, str) and inner:
                payload["inner_run_id"] = inner
            inbox.put_nowait(_Lifecycle(PRODUCER_FAILED, payload))

    # ── cancellation ─────────────────────────────────────────────────────────--
    def cancel_others(self, event: Event | None, policy_name: str) -> None:
        """Cancel every live Producer EXCEPT the subject (the producer of `event`) — kernel §8
        cancel-others. The run does NOT terminate: the cancelled tasks emit
        substrate.ProducerCancelled (drained by the still-running writer loop) and the run
        continues to quiescence. Idempotent — fires once per still-cancellable cohort; a
        repeat call with everyone already cancelled is a no-op (so a CANCEL_OTHERS policy that
        keeps matching does not thrash). `policy_name` is the TerminationPolicy's name — it
        rides the TerminationMatched frame and each ProducerCancelled's caller annotation."""
        # The subject is the Producer this decision is "about" — for a lifecycle event
        # (ProducerCompleted/…) the subject rides the PAYLOAD's producer ref (P-SUBJECT-ID),
        # not the envelope `producer` (null for substrate.* events); for an application event
        # it is the envelope producer. Check both.
        subject: str | None = None
        if event is not None:
            if event.producer is not None:
                subject = event.producer.instance
            elif isinstance(event.payload, dict):
                ref = event.payload.get("producer")
                if isinstance(ref, dict):
                    subject = ref.get("instance")
        victims = [
            (inst, task)
            for inst, task in list(self.task_by_instance.items())
            if inst != subject and not task.done()
        ]
        if not victims:
            return  # nothing left to cancel — do not emit a vacuous TerminationMatched
        self._bus.cycle(
            _Lifecycle(
                TERMINATION_MATCHED,
                {"policy": policy_name, "decision": Decision.CANCEL_OTHERS.value},
            )
        )
        for inst, task in victims:
            # v0.3: annotate the ProducerCancelled envelope with policy provenance
            # BEFORE task.cancel() dispatches, so the CancelledError handler reads
            # the annotation when it fires.
            self.cancel_reasons[inst] = {"cause": "policy", "caller": policy_name}
            task.cancel()  # the task's CancelledError handler enqueues ProducerCancelled

    def cancel_producer(
        self,
        instance: str,
        *,
        cause: str = "external",
        caller: str | None = None,
    ) -> dict[str, Any] | None:
        """Cancel one live Producer by instance id, annotating `cause`/`caller`.

        Returns the ProducerRef dict of the cancelled instance, or `None` if the instance is
        unknown / already completed. The public entry point is `Runtime.cancel_producer`, which
        delegates here; the full contract (thread-safety, provenance) is documented there.
        """
        task = self.task_by_instance.get(instance)
        kind = self.kind_by_instance.get(instance)
        if task is None or kind is None or task.done():
            return None
        # Write the annotation BEFORE task.cancel() dispatches so the CancelledError
        # handler in `_producer_task` reads it before enqueueing ProducerCancelled.
        reason: dict[str, Any] = {"cause": cause}
        if caller is not None:
            reason["caller"] = caller
        self.cancel_reasons[instance] = reason
        parent = self.parent_by_instance.get(instance)
        task.cancel()
        return {"kind": kind, "instance": instance, "parent": parent}
