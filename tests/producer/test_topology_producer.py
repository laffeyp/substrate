# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a Topology inside a Producer: what crosses, the inner record, and an inner failure."""

from msgspec import Struct

from substrate.event.kinds import PRODUCER_FAILED, RUN_FINALISED, RUN_STARTED
from substrate.event.lifecycle import RunFinalised
from substrate.producer.producer import Producer
from substrate.producer.topology_producer import Export, topology_producer
from substrate.record.record_reader import read_record
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.topology.topology import Initial, Topology


class Tick(Struct, frozen=True):
    n: int


class Secret(Struct, frozen=True):
    n: int


class Counted(Struct, frozen=True):
    total: int


class Done(Struct, frozen=True):
    pass


async def tick(_input):
    for n in range(3):
        yield Tick(n=n)
        yield Secret(n=n)


_TICKER = Producer(tick, (Tick, Secret))
_CLOCK = Topology(producers=(_TICKER,), initial=(Initial(_TICKER, None),))
_STUCK = Topology(
    producers=(_TICKER,),
    initial=(Initial(_TICKER, None),),
    termination=TerminationPolicy("never", lambda context: Decision.CONTINUE),
)
_TICKS = Export(Tick, Counted, lambda tick: Counted(total=tick.n + 1))
_END = Export(RunFinalised, Done, lambda finalised: Done())


def _around(inner, *exports):
    producer = topology_producer(inner, exports, record_root=lambda given: given["root"])
    return producer, lambda root: Topology(
        producers=(producer,), initial=(Initial(producer, {"root": str(root)}),)
    )


async def _outer_frames(tmp_path, inner, *exports):
    _, outer = _around(inner, *exports)
    await outer(tmp_path / "inner").run(tmp_path / "outer")
    return list(read_record(tmp_path / "outer"))


async def test_only_exported_events_cross_each_as_its_outer_event(tmp_path):
    frames = await _outer_frames(tmp_path, _CLOCK, _TICKS, _END)

    crossed = [
        (frame["kind"], frame["payload"])
        for frame in frames
        if not frame["kind"].startswith("substrate.")
    ]
    assert crossed == [
        ("Counted", {"total": 1}),
        ("Counted", {"total": 2}),
        ("Counted", {"total": 3}),
        ("Done", {}),
    ]


async def test_the_inner_run_has_a_whole_record_of_its_own(tmp_path):
    outer = await _outer_frames(tmp_path, _CLOCK, _TICKS)

    inner = list(read_record(tmp_path / "inner"))
    assert inner[0]["kind"] == RUN_STARTED
    assert inner[-1]["kind"] == RUN_FINALISED
    assert inner[0]["payload"]["run_id"] != outer[0]["payload"]["run_id"]


async def test_a_failed_inner_run_fails_the_producer_and_names_the_run(tmp_path):
    frames = await _outer_frames(tmp_path, _STUCK, _TICKS)

    (failed,) = [frame["payload"] for frame in frames if frame["kind"] == PRODUCER_FAILED]
    inner_run_id = next(read_record(tmp_path / "inner"))["payload"]["run_id"]
    assert failed["inner_run_id"] == inner_run_id


def test_the_exports_are_described_by_kind():
    producer, outer = _around(_CLOCK, _TICKS, _END)

    topology = outer("/unused")

    assert producer.emits == (Counted, Done)
    assert producer.export_map == {"Tick": "Counted", RUN_FINALISED: "Done"}
    assert topology.manifest(topology.bodies_for_run()).exports == producer.export_map
