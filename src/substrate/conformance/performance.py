# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The N-PERF-1 reference-shape append-rate probe (product N-PERF-1; technical §18).

The reference shape (N-PERF-1): 50 registered Predicates and 10 Views, where subscription
filtering reduces SUBSTANTIVE evaluations to <=5 Predicates per append. We build exactly
that: 10 Views and 50 Triggers, but each Trigger subscribes to a NARROW kind so only a
handful match any given append (the subscription index is what makes the floor achievable —
F-PRED-1). A single Producer emits a large burst of events; we measure wall-clock append
throughput (events appended / elapsed) with NoFsync so the disk does not dominate the
kernel-cycle measurement the floor is about.

This is the LIGHTWEIGHT probe the conformance harness (check 15) calls for a quick honest
floor read. The dedicated pytest-benchmark gate (test_performance.py) is the regression-vs-previous-
release-tag mechanism; both measure the same shape. Numbers are REAL — never fudged; if the
floor is not met on the host, the caller reports the measured rate and FAILS honestly.

SPEC-CONFIRM (review #5): the probe measures at the SUBSCRIPTION-FILTERED shape — <=5
substantive Predicate evaluations per append, not all 50. That is EXACTLY N-PERF-1's defined
shape: the requirement explicitly states that subscription filtering (F-PRED-1) reduces
substantive evaluations to <=5 per append, and that filtering "is what makes N-PERF-1's
stated shape achievable" (product §6). So the throughput floor — 40,000 appends/sec (product
amendment A2; revised down from the original 100K once the RFC-8785 canonical encode, which
dominates per-append cost, was in place) — is defined AGAINST the filtered shape, not "with all
50 predicates evaluating every append." The probe is at the right shape; do not read the floor as
the unfiltered worst case.
"""
from __future__ import annotations

"""
NOTE: This comment style above is insane. Very hard to read. Its hard to tell what is in here... conformance to what? 
is this the right place for these files?
"""

import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate._support.kinds import PRODUCER_COMPLETED
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
from substrate.termination.recipes import threshold_count
from substrate.view.standard import KindCount
from ..topology.definition import Initial, Topology
from ..producer.definition import Producer
from ..trigger import Trigger
from .._support.contracts import ViewShape
from ..view.definition import View
from .._support.names import ViewName
from ..record.record_writer import NoFsync

_BURST = 20_000


_KINDS = 10
_TRIGGERS_PER_KIND = 5
_BEAT_TYPES: tuple[type, ...] = tuple(
    type(f"Beat{i}", (Struct,), {"__annotations__": {"n": int}}, frozen=True) for i in range(_KINDS)
)


def _kind_count(kind: str) -> Callable[[], ViewShape]:
    return lambda: KindCount(kind)


def _identity(raw: Any) -> Any:
    return raw


def _never(j: int) -> Callable[[Any], bool]:

    def never(_c: Any) -> bool:
        return False

    never.__name__ = f"never{j}"
    return never


def _reference_topology(burst: int) -> Topology:

    async def beater(_input: Any) -> AsyncIterator[Any]:
        types = _BEAT_TYPES
        for n in range(burst):
            yield types[n % _KINDS](n=n)

    beater_p: Producer[Any, Any] = Producer(beater, tuple(_BEAT_TYPES), deterministic=True)
    views: list[View[Any]] = []
    triggers: list[Trigger[Any, Any]] = []
    for i, bt in enumerate(_BEAT_TYPES):
        kind = bt.__name__
        views.append(View(ViewName(f"v{i}"), _kind_count(kind), _identity))
        for j in range(_TRIGGERS_PER_KIND):
            triggers.append(
                Trigger(
                    on=bt,
                    start=beater_p,
                    when=_never(j),
                    input=lambda c: None,
                    policy=PerEvent(),
                )
            )
    return Topology(
        producers=(beater_p,),
        views=tuple(views),
        triggers=tuple(triggers),
        initial=(Initial(beater_p, None),),
        termination=threshold_count(PRODUCER_COMPLETED, 1),
    )


async def measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]:
    topo = _reference_topology(burst)
    started = time.perf_counter()
    await Runtime(root, fsync=NoFsync(), admission=4096).run(topo)
    elapsed = time.perf_counter() - started
    n = sum(1 for _ in read_record(root))
    rate = n / elapsed if elapsed > 0 else 0.0
    return rate, n
