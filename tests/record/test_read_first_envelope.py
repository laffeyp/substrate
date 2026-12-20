# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `read_first_envelope` reads only a record's first frame."""

from pathlib import Path

from msgspec import Struct

from substrate.event.kinds import RUN_STARTED
from substrate.record.record_reader import read_first_envelope, read_record
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer


class Tick(Struct, frozen=True):
    n: int


async def _ticks(_input):
    for i in range(5):
        yield Tick(n=i)


_ticker = Producer(_ticks, (Tick,))
_topo = Topology(
    producers=(_ticker,), initial=(Initial(_ticker, input=None),), termination=quiescence()
)


async def test_read_first_envelope_reads_only_the_first_frame(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_topo)

    first = read_first_envelope(root)

    assert first == next(iter(read_record(root)))
    assert first["kind"] == RUN_STARTED and first["seq"] == 0


def test_an_absent_record_has_no_first_envelope(tmp_path: Path) -> None:
    assert read_first_envelope(tmp_path / "missing") is None
