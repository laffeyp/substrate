# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Measures how many events per second a run of the reference topology appends, for check 15."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from msgspec import defstruct

from substrate.event.kinds import PRODUCER_COMPLETED
from substrate.predicate.predicate import Predicate
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.record.record_writer import NoFsync
from substrate.termination.recipes import threshold_count
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger
from substrate.view.standard import kind_count

_BURST = 20_000
_ADMISSION = 4096
_KINDS = 10
_TRIGGERS_PER_KIND = 5
_BEAT_TYPES = tuple(defstruct(f"Beat{i}", [("n", int)], frozen=True) for i in range(_KINDS))


def _never(number: int) -> Predicate[object]:
    def never(_context: object) -> bool:
        return False

    never.__name__ = f"never{number}"
    return Predicate(never)


def _reference_topology(burst: int) -> Topology:
    async def beater(_input: object) -> AsyncIterator[Any]:
        for n in range(burst):
            yield _BEAT_TYPES[n % _KINDS](n=n)

    beat_producer: Producer[None, Any] = Producer(beater, _BEAT_TYPES, deterministic=True)
    return Topology(
        producers=(beat_producer,),
        views=tuple(kind_count(beat_type) for beat_type in _BEAT_TYPES),
        triggers=tuple(
            Trigger(
                on=beat_type,
                start=beat_producer,
                when=_never(number),
                input=lambda context: None,
            )
            for beat_type in _BEAT_TYPES
            for number in range(_TRIGGERS_PER_KIND)
        ),
        initial=(Initial(beat_producer, None),),
        termination=threshold_count(PRODUCER_COMPLETED, 1),
    )


async def measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]:
    topology = _reference_topology(burst)
    started = time.perf_counter()
    await topology.run(root, fsync=NoFsync(), admission=_ADMISSION)
    elapsed = time.perf_counter() - started
    appended = sum(1 for _ in read_record(root))
    rate = appended / elapsed if elapsed > 0 else 0.0
    return rate, appended
