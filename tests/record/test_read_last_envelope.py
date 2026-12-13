# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`read_last_envelope`: the record's tail from its last frame (lens audit F310)."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

from msgspec import Struct

from substrate.kernel.log.record_reader import read_last_envelope, read_record
from substrate.kernel.runtime import Runtime
from substrate.termination import threshold_count
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.log import framing


class Tick(Struct, frozen=True):
    n: int


async def _ticks(_inp: object) -> AsyncIterator[Tick]:
    for n in range(5):
        yield Tick(n=n)


_ticker = Producer(_ticks, (Tick,), deterministic=True)

_topo = Topology(
    producers=(_ticker,),
    initial=(Initial(_ticker, input={}),),
    termination=threshold_count("Tick", 5),
)


async def test_the_last_envelope_is_read_records_last(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_topo)
    assert read_last_envelope(root) == list(read_record(root))[-1]


async def test_a_cut_final_frame_is_skipped(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_topo)
    hot = sorted(root.glob("events-*.open.jsonl"))[-1]
    with hot.open("ab") as f:
        f.write(b'{"crc":"0000')  # a writer died mid-append
    assert read_last_envelope(root) == list(read_record(root))[-1]


def _env(seq: int, text: str) -> dict:
    return {
        "seq": seq,
        "kind": "X",
        "payload": {"text": text},
        "producer": None,
        "schema": "X@1",
        "t": 0.0,
    }


def test_a_frame_longer_than_the_first_window(tmp_path: Path) -> None:
    root = tmp_path / "run.record"
    root.mkdir()
    big = "z" * (200 * 1024)
    (root / "events-000001.open.jsonl").write_bytes(
        framing.frame(_env(0, "a")) + framing.frame(_env(1, big))
    )
    last = read_last_envelope(root)
    assert last is not None and last["seq"] == 1 and last["payload"]["text"] == big


def test_an_empty_or_absent_record_has_no_last_envelope(tmp_path: Path) -> None:
    assert read_last_envelope(tmp_path / "absent") is None
    root = tmp_path / "empty.record"
    root.mkdir()
    (root / "events-000001.open.jsonl").write_bytes(b"")
    assert read_last_envelope(root) is None
