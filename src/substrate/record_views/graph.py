# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Graph projections: `topology_graph(record)` reads the static Producer-kind structure from the
RunStarted manifest; `run_graph(record)` reconstructs the dynamic run-as-graph — every Producer
instance as a node, its spawn link, its lifecycle span, and the events it emitted."""

from __future__ import annotations

from collections.abc import Iterable
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from ..kernel.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    RunFailureReason,
    RunStatus,
)
from ..kernel.envelope import ProducerRef
from ..kernel.lifecycle import TriggerFired
from ..kernel.log.read_model import Record
from ..kernel.termination import Decision


class ProducerStatus(StrEnum):
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RUNNING = "running"
    INTERRUPTED = "interrupted"


_END_KINDS = {
    PRODUCER_COMPLETED: ProducerStatus.COMPLETED,
    PRODUCER_FAILED: ProducerStatus.FAILED,
    PRODUCER_CANCELLED: ProducerStatus.CANCELLED,
}
_RUN_FAILURE_REASONS = frozenset(RunFailureReason)


class ProducerNode(Struct, frozen=True):
    kind: str
    emits: tuple[str, ...]
    deterministic: bool
    is_initial: bool


class TriggerEdge(Struct, frozen=True):
    id: str
    policy: str
    on: tuple[str, ...]
    starts: str


class RouteEdge(Struct, frozen=True):
    id: str
    slot: str


class TopologyGraph(Struct, frozen=True):
    producers: tuple[ProducerNode, ...]
    triggers: tuple[TriggerEdge, ...]
    routes: tuple[RouteEdge, ...]
    views: tuple[str, ...]
    termination: tuple[str, ...]


def topology_graph(record: Record | Path | str | Iterable[dict[str, Any]]) -> TopologyGraph:
    manifest = Record.of(record).topology()
    initial = frozenset(manifest.initial_kinds())
    return TopologyGraph(
        producers=tuple(
            ProducerNode(
                kind=pk.kind,
                emits=tuple(sorted(pk.schemas)),
                deterministic=pk.deterministic,
                is_initial=pk.kind in initial,
            )
            for pk in manifest.producer_kinds
        ),
        triggers=tuple(
            TriggerEdge(id=t.id, policy=t.firing_policy, on=tuple(t.subscription), starts=t.starts)
            for t in manifest.triggers
        ),
        routes=tuple(RouteEdge(id=r.id, slot=r.slot) for r in manifest.routes),
        views=tuple(manifest.views),
        termination=tuple(manifest.policies),
    )


class ProducerInstance(Struct, frozen=True):
    kind: str
    instance: str
    parent: str | None
    trigger_id: str | None
    firing_key: str | None
    input_sha256: str | None
    fired_seq: int | None
    started_seq: int | None
    ended_seq: int | None
    status: ProducerStatus
    emitted: tuple[str, ...]


class RunGraph(Struct, frozen=True):
    instances: tuple[ProducerInstance, ...]
    status: RunStatus
    final_reason: str | None
    paused_on: str | None


def run_graph(record: Record | Path | str | Iterable[dict[str, Any]]) -> RunGraph:
    fired: dict[str, tuple[TriggerFired, int]] = {}
    started: dict[str, tuple[ProducerRef, int]] = {}
    ended: dict[str, tuple[ProducerStatus, int]] = {}
    emitted: dict[str, list[str]] = {}
    finalised = False
    final_reason: str | None = None
    paused = False
    paused_at: int | None = None
    paused_resume_condition: str | None = None
    last_seq = -1
    run_number = 0
    run_of: dict[str, int] = {}
    opened = False

    for event in Record.of(record).events():
        kind = event.kind
        payload = event.payload
        seq = event.seq
        last_seq = max(last_seq, seq)
        if kind == RUN_STARTED:
            if opened:
                run_number += 1
            opened = True
            finalised = False
            final_reason = None
            paused_at = None
            paused_resume_condition = None
        elif kind == TRIGGER_FIRED:
            fired[payload.instance] = (payload, seq)
            run_of[payload.instance] = run_number
        elif kind == PRODUCER_STARTED:
            started[payload.producer.instance] = (payload.producer, seq)
            run_of[payload.producer.instance] = run_number
        elif kind in _END_KINDS:
            ended[payload.producer.instance] = (_END_KINDS[kind], seq)
        elif kind == RUN_FINALISED:
            finalised = True
            final_reason = str(payload.reason) if payload.reason else None
        elif kind == TERMINATION_MATCHED and payload.decision == Decision.PAUSE_AWAIT_INPUT.value:
            paused_at = seq
            rc = payload.resume_condition
            paused_resume_condition = str(rc) if rc else None
        elif not kind.startswith("substrate.") and event.producer is not None:
            emitted.setdefault(event.producer.instance, []).append(kind)

    paused = paused_at is not None and paused_at == last_seq
    instances: list[ProducerInstance] = []
    for inst in set(fired) | set(started):
        f = fired.get(inst)
        fire, fired_seq = f if f else (None, None)
        s = started.get(inst)
        reference, start_seq = s if s else (None, None)
        end = ended.get(inst)
        if end is not None:
            status, end_seq = end
        else:
            over = run_of[inst] < run_number or finalised or paused
            status, end_seq = (
                (ProducerStatus.INTERRUPTED if over else ProducerStatus.RUNNING),
                None,
            )
        instances.append(
            ProducerInstance(
                kind=str(
                    (fire.factory if fire else None)
                    or (reference.kind if reference else None)
                    or "<unknown>"
                ),
                instance=inst,
                parent=reference.parent if reference else None,
                trigger_id=fire.trigger_id if fire else None,
                firing_key=fire.firing_key if fire else None,
                input_sha256=fire.input_sha256 if fire else None,
                fired_seq=fired_seq,
                started_seq=start_seq if s else fired_seq,
                ended_seq=end_seq,
                status=status,
                emitted=tuple(emitted.get(inst, [])),
            )
        )
    instances.sort(
        key=lambda p: (p.started_seq if p.started_seq is not None else 1 << 62, p.instance)
    )
    if finalised:
        run_status = (
            RunStatus.FAILED if final_reason in _RUN_FAILURE_REASONS else RunStatus.FINALISED
        )
    elif paused:
        run_status = RunStatus.PAUSED
    else:
        run_status = RunStatus.INCOMPLETE
    return RunGraph(
        instances=tuple(instances),
        status=run_status,
        final_reason=final_reason,
        paused_on=paused_resume_condition if run_status == RunStatus.PAUSED else None,
    )
