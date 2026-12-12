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
floor read. The dedicated pytest-benchmark gate (test_perf.py) is the regression-vs-previous-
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

import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.kernel.kinds import PRODUCER_COMPLETED
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.trigger import PerEvent
from substrate.termination import threshold_count
from substrate.views import KindCount
from ..kernel.topology import Initial, Topology
from ..kernel.producer import Producer
from ..kernel.trigger import Trigger
from ..kernel.protocols import View as _ViewProto
from ..kernel.view import View
from ..kernel.names import ViewName
from ..kernel.log.record_writer import NoFsync

# the burst size: enough events to amortize startup, bounded so the probe stays well under
# the test timeout even on slow hardware.
_BURST = 20_000


# 10 distinct event kinds (Beat0..Beat9). N-PERF-1's shape is 50 registered Predicates but
# subscription filtering (F-PRED-1) reduces SUBSTANTIVE evaluations to <=5 per append — so we
# register 50 Triggers spread 5-per-kind across 10 kinds, and the Producer round-robins the
# kinds. Each append is of ONE kind, so the subscription index consults exactly the 5 Triggers
# (and the 1 View) for that kind — NOT all 50. Measuring all-50-per-append would be a harsher
# shape than the floor is defined against and would understate the rate.
_KINDS = 10
_TRIGGERS_PER_KIND = 5  # 10 * 5 = 50 registered Triggers; <=5 substantive per append (F-PRED-1)
_BEAT_TYPES: tuple[type, ...] = tuple(
    type(f"Beat{i}", (Struct,), {"__annotations__": {"n": int}}, frozen=True) for i in range(_KINDS)
)


def _kind_count(kind: str) -> Callable[[], _ViewProto]:
    """A zero-arg factory that mints a fresh KindCount View over one kind (a View accumulates run
    state, so the declaration holds a factory, not a View)."""
    return lambda: KindCount(kind)


def _identity(raw: Any) -> Any:
    """The perf Views are never read (the probe measures append throughput, not View values), so
    each decodes to its raw projection value unchanged."""
    return raw


def _never(j: int) -> Callable[[Any], bool]:
    """One of the five distinct always-False predicates per kind. Each carries its own name so the
    five Triggers on one kind derive five distinct ids (`beater-never{j}-on-beat{i}`) — the
    declaration refuses two Triggers that derive one id, and a per-kind suffix is what tells them
    apart. The predicate stays False so the measurement is pure cycle cost (no Producer spawn)."""

    def never(_c: Any) -> bool:
        return False

    never.__name__ = f"never{j}"
    return never


def _reference_topology(burst: int) -> Topology:
    """The N-PERF-1 shape as a frozen declaration: 10 Views + 50 Triggers across 10 event kinds
    (5 Triggers + 1 View per kind), one Producer round-robining the 10 kinds so subscription
    filtering yields <=5 substantive Predicate evaluations per append (F-PRED-1). The beater kind
    derives from its body; the Trigger ids derive as `beater-never{j}-on-beat{i}` and the View
    names are `v{i}`; no author string names a part on the record."""

    async def beater(_input: Any) -> AsyncIterator[Any]:
        types = _BEAT_TYPES
        for n in range(burst):
            yield types[n % _KINDS](n=n)  # round-robin the 10 kinds

    beater_p: Producer[Any, Any] = Producer(beater, tuple(_BEAT_TYPES), deterministic=True)
    views: list[View[Any]] = []
    triggers: list[Trigger[Any, Any]] = []
    for i, bt in enumerate(_BEAT_TYPES):
        kind = bt.__name__
        # one View per kind (10 total), subscription-filtered to that kind
        views.append(View(ViewName(f"v{i}"), _kind_count(kind), _identity))
        # 5 Triggers per kind (50 total), each subscribed ONLY to that kind (via `on=bt`) so the
        # subscription index consults exactly 5 per append; predicate stays False (pure cycle cost).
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
    """Run the reference-shape topology and return (appends_per_second, n_appends). NoFsync so
    the disk does not dominate the kernel-cycle measurement the N-PERF-1 floor is about."""
    topo = _reference_topology(burst)
    started = time.perf_counter()
    await Runtime(root, fsync=NoFsync(), admission=4096).run(topo)
    elapsed = time.perf_counter() - started
    n = sum(1 for _ in read_record(root))
    rate = n / elapsed if elapsed > 0 else 0.0
    return rate, n
