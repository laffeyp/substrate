# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Measures how many events per second a run of the reference topology appends, for check 15."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.event.kinds import PRODUCER_COMPLETED
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
from substrate.termination.recipes import threshold_count
from substrate.view.standard import KindCount
from ..topology.definition import Initial, Topology
from ..producer.definition import Producer
from ..trigger import Trigger
from ..view.definition import View, ViewName, ViewShape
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
