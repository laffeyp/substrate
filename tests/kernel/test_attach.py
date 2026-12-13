# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Live-attach follower tests (technical §13, F-PERS-4).

The follower is read-only by construction: it never opens a file for write, never takes
the lock, never signals the writer. These tests exercise (a) reading a closed record,
(b) following a record across simulated growth (partial tail ignored until complete), and
(c) the read-only guarantee (no .lock created, segment bytes + mtime unchanged)."""

import os

from msgspec import Struct

from substrate.kernel.log.live import LiveRecord, attach
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.termination import threshold_count
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer


class CountReached(Struct, frozen=True):
    n: int


async def counter(_input):
    for n in range(1, 4):
        yield CountReached(n=n)


_counter = Producer(counter, (CountReached,))
_topo = Topology(
    producers=(_counter,),
    initial=(Initial(_counter, input=None),),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


async def test_attach_reads_a_closed_record_in_seq_order(tmp_path):
    await Runtime(tmp_path / "run").run(_topo)
    live = attach(tmp_path / "run")
    got = live.read_new()
    expected = list(read_record(tmp_path / "run"))
    assert [e["seq"] for e in got] == [e["seq"] for e in expected]
    assert got[0]["kind"] == "substrate.RunStarted"
    assert got[-1]["kind"] == "substrate.RunFinalised"
    assert live.read_new() == []


async def test_follow_stops_at_run_finalised(tmp_path):
    await Runtime(tmp_path / "run").run(_topo)
    live = attach(tmp_path / "run", poll_ms=1)
    frames = list(live.follow(until=lambda env: env["kind"] == "substrate.RunFinalised"))
    assert frames[-1]["kind"] == "substrate.RunFinalised"
    assert sum(1 for f in frames if f["kind"] == "substrate.RunFinalised") == 1


async def test_follower_ignores_a_partial_trailing_frame(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    from substrate.kernel.log import framing

    complete = framing.frame(
        {"seq": 0, "kind": "X", "schema": "X@1", "producer": None, "t": 1.0, "payload": {"n": 1}}
    )
    hot = root / "events-000001.open.jsonl"
    hot.write_bytes(complete + b'{"seq":1,"kind":"X","sch')
    live = LiveRecord(root, poll_ms=1)
    got = live.read_new()
    assert [e["seq"] for e in got] == [0]
    rest = framing.frame(
        {"seq": 1, "kind": "X", "schema": "X@1", "producer": None, "t": 2.0, "payload": {"n": 2}}
    )
    hot.write_bytes(complete + rest)
    got2 = live.read_new()
    assert [e["seq"] for e in got2] == [1]


async def test_follow_across_a_segment_roll_no_duplicate_or_skipped_frames(tmp_path, monkeypatch):
    import substrate.kernel.log.record_writer as record_mod

    monkeypatch.setattr(record_mod, "SEGMENT_MAX_BYTES", 256)

    class Big(Struct, frozen=True):
        blob: str

    async def chatty(_input):
        for n in range(12):
            yield Big(blob=f"event-{n:03d}-{'x' * 40}")

    chatty_p = Producer(chatty, (Big,))
    big_topo = Topology(
        producers=(chatty_p,),
        initial=(Initial(chatty_p, input=None),),
        termination=threshold_count("substrate.ProducerCompleted", 1),
    )

    root = tmp_path / "run"
    await Runtime(root).run(big_topo)
    sealed = list(root.glob("events-*.jsonl"))
    sealed = [p for p in sealed if not p.name.endswith(".open.jsonl")]
    assert len(sealed) >= 1, "test did not produce a segment roll"

    recorded = [e["seq"] for e in read_record(root)]
    followed = [e["seq"] for e in attach(root).read_new()]
    assert followed == recorded
    assert len(followed) == len(set(followed))


async def test_follower_is_read_only_no_lock_no_mutation(tmp_path):
    await Runtime(tmp_path / "run").run(_topo)
    root = tmp_path / "run"
    hot = next(root.glob("events-*.jsonl"))
    before_bytes = hot.read_bytes()
    before_mtime = hot.stat().st_mtime_ns
    before_listing = sorted(p.name for p in root.iterdir())

    live = attach(root)
    list(live.follow(until=lambda env: env["kind"] == "substrate.RunFinalised"))

    assert hot.read_bytes() == before_bytes
    assert hot.stat().st_mtime_ns == before_mtime
    assert sorted(p.name for p in root.iterdir()) == before_listing
    assert not (root / ".lock").exists()


async def test_follower_opens_files_read_only(tmp_path, monkeypatch):
    await Runtime(tmp_path / "run").run(_topo)
    real_open = os.open
    seen_flags: list[int] = []

    def spy_open(path, flags, *a, **k):
        seen_flags.append(flags)
        return real_open(path, flags, *a, **k)

    monkeypatch.setattr("substrate.kernel.log.live.os.open", spy_open)
    live = attach(tmp_path / "run")
    live.read_new()
    assert seen_flags, "the follower opened at least one segment"
    write_bits = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT
    for f in seen_flags:
        assert f & write_bits == 0, f"follower opened a file with a write/create flag: {f:#o}"
