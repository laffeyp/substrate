# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a Topology embedded as a Producer: exported kinds, inner records and inner failures."""

from enum import StrEnum
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from substrate.event.lifecycle import RunFinalised
from substrate.producer.exceptions import InnerRootRequiredError
from substrate.producer.producer import Producer
from substrate.producer.topology_producer import Export, topology_producer
from substrate.record.record_reader import read_record
from substrate.termination.recipes import threshold_count
from substrate.topology.topology import Initial, Topology
from substrate.view.view import View, ViewName
from substrate_testing.conformance.run_checks import BASIC, CountReached


class _Kind(StrEnum):
    EMBEDDED = "embedded"
    EMBEDDED_INNER = "embedded_inner"
    EMBEDDED_MIDDLE = "embedded_mid"


class Tick(Struct, frozen=True):
    n: int


class MiddleTick(Struct, frozen=True):
    n: int


class OuterTick(Struct, frozen=True):
    n: int


class RunDone(Struct, frozen=True):
    pass


async def ticker(_input):
    for n in range(3):
        yield Tick(n=n)


async def failing(_input):
    raise RuntimeError("inner producer boom")
    yield


def _explode(_state, _event):
    raise RuntimeError("inner view exploded")


_TICKER = Producer(ticker, (Tick,))
_FAILING = Producer(failing, (Tick,))
_CLOCK = Topology(
    producers=(_TICKER,),
    initial=(Initial(_TICKER, None),),
    termination=threshold_count(PRODUCER_COMPLETED, 1),
)
_FAILING_PRODUCER = Topology(producers=(_FAILING,), initial=(Initial(_FAILING, None),))
_FAILING_RUN = Topology(
    producers=(_TICKER,),
    views=(View(ViewName("boom"), lambda: None, lambda state: state, on=Tick, fold=_explode),),
    initial=(Initial(_TICKER, None),),
)


def _inner_root(given: object) -> Path:
    if not isinstance(given, dict):
        raise InnerRootRequiredError("inner_root is required")
    root = given.get("inner_root")
    if not root:
        raise InnerRootRequiredError("inner_root is required")
    return Path(root)


def _around(
    inner,
    given,
    *,
    exports: tuple[Export, ...] | None = None,
    name=_Kind.EMBEDDED,
):
    rules = exports or (Export(Tick, OuterTick, lambda tick: OuterTick(n=tick.n)),)
    producer = topology_producer(
        inner,
        rules,
        record_root=_inner_root,
        name=name,
    )
    return Topology(producers=(producer,), initial=(Initial(producer, given),))


def _at(root):
    return {"inner_root": str(root)}


async def _outer_frames(topology, tmp_path, **options):
    result = await topology.run(tmp_path / "outer", **options)
    assert result.status == "finalised"
    return list(read_record(tmp_path / "outer"))


def _inner_frames(tmp_path):
    return list(read_record(tmp_path / "inner"))


def _payloads(frames, kind):
    return [frame["payload"] for frame in frames if frame["kind"] == kind]


def _kinds(frames):
    return [frame["kind"] for frame in frames]


async def test_only_mapped_kinds_cross_the_boundary(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path)

    assert _payloads(outer, "OuterTick") == [{"n": 0}, {"n": 1}, {"n": 2}]
    assert "Tick" not in _kinds(outer)


async def test_the_inner_run_has_a_whole_record_of_its_own(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path)

    inner = _inner_frames(tmp_path)
    assert (inner[0]["kind"], inner[-1]["kind"]) == (RUN_STARTED, RUN_FINALISED)
    assert "Tick" in _kinds(inner)
    assert [frame["seq"] for frame in inner] == list(range(len(inner)))
    assert inner[0]["payload"]["run_id"] != outer[0]["payload"]["run_id"]


async def test_a_full_outer_bus_slows_what_crosses_and_not_the_inner_run(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path, admission=1)

    assert _payloads(outer, "OuterTick") == [{"n": 0}, {"n": 1}, {"n": 2}]
    assert _inner_frames(tmp_path)[-1]["kind"] == RUN_FINALISED


async def test_an_inner_producer_that_fails_does_not_fail_the_outer_one(tmp_path):
    outer = await _outer_frames(_around(_FAILING_PRODUCER, _at(tmp_path / "inner")), tmp_path)

    assert PRODUCER_FAILED in _kinds(_inner_frames(tmp_path))
    assert PRODUCER_COMPLETED in _kinds(outer)


async def test_an_inner_run_that_fails_fails_the_outer_producer_and_is_named(tmp_path):
    outer = await _outer_frames(_around(_FAILING_RUN, _at(tmp_path / "inner")), tmp_path)

    (failed,) = _payloads(outer, PRODUCER_FAILED)
    assert failed["inner_run_id"] == _inner_frames(tmp_path)[0]["payload"]["run_id"]


async def test_an_embedded_topology_may_embed_another(tmp_path):
    middle = _around(
        _CLOCK,
        _at(tmp_path / "deep"),
        exports=(Export(Tick, MiddleTick, lambda tick: MiddleTick(n=tick.n)),),
        name=_Kind.EMBEDDED_INNER,
    )
    whole = _around(
        middle,
        _at(tmp_path / "inner"),
        name=_Kind.EMBEDDED_MIDDLE,
        exports=(Export(MiddleTick, OuterTick, lambda tick: OuterTick(n=tick.n)),),
    )

    outer = await _outer_frames(whole, tmp_path)

    assert _payloads(outer, "OuterTick") == [{"n": 0}, {"n": 1}, {"n": 2}]
    for name in ("deep", "inner", "outer"):
        assert (tmp_path / name / "manifest.json").exists()


async def test_the_default_export_tells_of_the_end_of_the_inner_run(tmp_path):
    topology = _around(
        _CLOCK,
        _at(tmp_path / "inner"),
        exports=(Export(RunFinalised, RunDone, lambda _finalised: RunDone()),),
    )

    outer = await _outer_frames(topology, tmp_path)

    assert _kinds(outer).count("RunDone") == 1
    assert "Tick" not in _kinds(outer)


async def test_the_default_export_says_nothing_of_a_run_that_failed(tmp_path):
    topology = _around(
        _FAILING_RUN,
        _at(tmp_path / "inner"),
        exports=(Export(RunFinalised, RunDone, lambda _finalised: RunDone()),),
    )

    outer = await _outer_frames(topology, tmp_path)

    assert _kinds(outer).count(PRODUCER_FAILED) == 1
    assert PRODUCER_EMITTED_INVALID not in _kinds(outer)


async def test_the_record_describes_the_exports_once(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path)

    described = outer[0]["payload"]["topology"]
    (kind,) = described["producer_kinds"]
    assert (kind["kind"], kind["export_map"]) == ("embedded", {"Tick": "OuterTick"})
    assert described["exports"] == {"Tick": "OuterTick"}


@pytest.mark.parametrize("given", [None, {}, {"inner_root": ""}])
async def test_an_input_without_a_place_for_the_inner_record_fails_the_producer(tmp_path, given):
    outer = await _outer_frames(_around(_CLOCK, given), tmp_path)

    (failed,) = _payloads(outer, PRODUCER_FAILED)
    assert failed["error"].startswith("InnerRootRequiredError")
    assert "inner_root" in failed["error"]
    assert list(tmp_path.glob("**/inner-*")) == []


async def test_a_typed_input_and_a_dict_are_recorded_and_read_alike(tmp_path):
    place = str(tmp_path / "inner")

    outer = await _outer_frames(_around(_CLOCK, {"inner_root": place}), tmp_path)

    (fired,) = _payloads(outer, TRIGGER_FIRED)
    assert fired["resolved_input"] == {"inner_root": place}
    assert _kinds(outer).count("OuterTick") == 3
    assert _inner_frames(tmp_path)


async def test_a_topology_of_the_conformance_suite_can_be_embedded(tmp_path):
    topology = _around(
        BASIC,
        _at(tmp_path / "inner"),
        exports=(Export(CountReached, OuterTick, lambda reached: OuterTick(n=reached.n)),),
    )

    outer = await _outer_frames(topology, tmp_path)

    assert outer[0]["payload"]["topology"]["exports"] == {"CountReached": "OuterTick"}
    assert "OuterTick" in _kinds(outer)
    assert "CountReached" not in _kinds(outer)


def test_a_body_that_carries_the_old_attribute_exports_nothing():
    async def start(_input):
        yield OuterTick(n=0)

    start.__substrate_export_map__ = {"Tick": "OuterTick"}
    plain = Producer(start, (OuterTick,), name=_Kind.EMBEDDED)
    topology = Topology(producers=(plain,), initial=(Initial(plain, None),))

    (described,) = topology.manifest(topology.bodies_for_run()).producer_kinds

    assert described.export_map is None


def test_topology_producer_carries_export_map_from_its_exports():
    inner = _CLOCK
    rules = (Export(Tick, OuterTick, lambda tick: OuterTick(n=tick.n)),)
    producer = topology_producer(
        inner,
        rules,
        record_root=_inner_root,
        name=_Kind.EMBEDDED,
    )
    topology = Topology(
        producers=(producer,), initial=(Initial(producer, {"inner_root": "/tmp/x"}),)
    )
    manifest = topology.manifest(topology.bodies_for_run())
    assert producer.export_map == manifest.exports == {"Tick": "OuterTick"}
