# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Composition tests — substrate as a Producer (technical §20; conformance check 7).

Check 7: an embedded substrate exports ONLY mapped kinds; inner control-plane (substrate.*)
events do NOT cross; outer congestion blocks at the boundary. Plus inner-failure surfacing
and a nested-depth smoke test."""

from enum import StrEnum

from msgspec import Struct

from substrate.producer.embedded import Embedded, EmbeddedSubstrate
from substrate.event import Subscription
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.termination.recipes import threshold_count
from substrate.termination.policy import quiescence
from substrate.producer.definition import Producer
from substrate.topology.definition import Initial, Topology
from substrate.view.definition import View
from substrate._support.names import ViewName


class _Kind(StrEnum):
    EMBEDDED = "embedded"
    EMBEDDED_INNER = "embedded_inner"
    EMBEDDED_MID = "embedded_mid"


class Tick(Struct, frozen=True):
    n: int


async def ticker(_input):
    for n in range(3):
        yield Tick(n=n)


_ticker = Producer(ticker, (Tick,))

_inner_topo = Topology(
    producers=(_ticker,),
    initial=(Initial(_ticker, input=None),),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


class OuterTick(Struct, frozen=True):
    n: int


def _embedding(inner, emits, inner_root, name=_Kind.EMBEDDED, **embedded_kw):
    emb = Embedded.of(inner, emits, name=name, **embedded_kw)
    return Topology(
        producers=(emb,),
        initial=(Initial(emb, input={"inner_root": str(inner_root)}),),
        termination=quiescence(),
    )


def _outer_topo(tmp_root):
    inner_root = tmp_root / "inner"
    topo = _embedding(_inner_topo, (OuterTick,), inner_root, exports={Tick: OuterTick})
    return topo, inner_root


async def test_only_mapped_kinds_cross_the_boundary(tmp_path):
    topo, inner_root = _outer_topo(tmp_path)
    result = await Runtime(tmp_path / "outer").run(topo)
    assert result.status == "finalised"
    outer = list(read_record(tmp_path / "outer"))
    outer_kinds = [e["kind"] for e in outer]

    outer_ticks = [e for e in outer if e["kind"] == "OuterTick"]
    assert [e["payload"]["n"] for e in outer_ticks] == [0, 1, 2]

    assert "Tick" not in outer_kinds

    inner = list(read_record(inner_root))
    inner_run_id = next(
        e["payload"]["run_id"] for e in inner if e["kind"] == "substrate.RunStarted"
    )
    outer_run_id = next(
        e["payload"]["run_id"] for e in outer if e["kind"] == "substrate.RunStarted"
    )
    assert inner_run_id != outer_run_id
    assert inner[-1]["kind"] == "substrate.RunFinalised"
    assert any(e["kind"] == "Tick" for e in inner)


async def test_inner_record_is_complete_and_independent(tmp_path):
    topo, inner_root = _outer_topo(tmp_path)
    await Runtime(tmp_path / "outer").run(topo)
    inner = list(read_record(inner_root))
    assert inner[0]["kind"] == "substrate.RunStarted"
    assert inner[-1]["kind"] == "substrate.RunFinalised"
    assert [e["seq"] for e in inner] == list(range(len(inner)))


async def test_outer_congestion_throttles_the_translator_inner_untouched(tmp_path):
    topo, inner_root = _outer_topo(tmp_path)
    result = await Runtime(tmp_path / "outer", admission=1).run(topo)
    assert result.status == "finalised"
    outer_ticks = [e for e in read_record(tmp_path / "outer") if e["kind"] == "OuterTick"]
    assert [e["payload"]["n"] for e in outer_ticks] == [0, 1, 2]
    inner = list(read_record(inner_root))
    assert inner[-1]["kind"] == "substrate.RunFinalised"


async def failing_inner(_input):
    raise RuntimeError("inner producer boom")
    yield  # pragma: no cover - makes this an async generator


_boomer = Producer(failing_inner, (Tick,))

_failing_inner_topo = Topology(
    producers=(_boomer,),
    initial=(Initial(_boomer, input=None),),
    termination=quiescence(),
)


async def test_inner_failure_surfaces_as_outer_producer_failed_with_run_id(tmp_path):
    inner_root = tmp_path / "inner"
    outer = _embedding(_failing_inner_topo, (OuterTick,), inner_root, exports={Tick: OuterTick})

    await Runtime(tmp_path / "outer").run(outer)
    outer_envs = list(read_record(tmp_path / "outer"))
    inner = list(read_record(inner_root))
    assert any(e["kind"] == "substrate.ProducerFailed" for e in inner)
    assert any(e["kind"] == "substrate.ProducerCompleted" for e in outer_envs)


class BoomView:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"Tick"}))

    def update(self, event):
        raise RuntimeError("inner view exploded")

    def value(self):
        return None


_inner_run_failure_topo = Topology(
    producers=(_ticker,),
    views=(View(ViewName("boom"), BoomView, lambda raw: raw),),
    initial=(Initial(_ticker, input=None),),
    termination=quiescence(),
)


async def test_inner_run_failure_surfaces_as_outer_producer_failed(tmp_path):
    inner_root = tmp_path / "inner"
    outer = _embedding(_inner_run_failure_topo, (OuterTick,), inner_root, exports={Tick: OuterTick})

    await Runtime(tmp_path / "outer").run(outer)
    outer_envs = list(read_record(tmp_path / "outer"))
    failed = [e for e in outer_envs if e["kind"] == "substrate.ProducerFailed"]
    assert len(failed) == 1
    inner_run_id = next(
        e["payload"]["run_id"]
        for e in read_record(inner_root)
        if e["kind"] == "substrate.RunStarted"
    )
    assert failed[0]["payload"].get("inner_run_id") == inner_run_id


async def test_nested_embedding_two_levels(tmp_path):
    deep_root = tmp_path / "deep"
    mid_root = tmp_path / "mid"

    class MidTick(Struct, frozen=True):
        n: int

    _mid_topo = _embedding(
        _inner_topo, (MidTick,), deep_root, _Kind.EMBEDDED_INNER, exports={Tick: MidTick}
    )
    _outer = _embedding(
        _mid_topo, (OuterTick,), mid_root, _Kind.EMBEDDED_MID, exports={MidTick: OuterTick}
    )

    result = await Runtime(tmp_path / "outer").run(_outer)
    assert result.status == "finalised"
    outer_ticks = [e for e in read_record(tmp_path / "outer") if e["kind"] == "OuterTick"]
    assert [e["payload"]["n"] for e in outer_ticks] == [0, 1, 2]
    assert (deep_root / "manifest.json").exists()
    assert (mid_root / "manifest.json").exists()
    assert (tmp_path / "outer" / "manifest.json").exists()


class RunDone(Struct, frozen=True):
    pass


async def test_default_export_surfaces_inner_run_finalised(tmp_path):
    inner_root = tmp_path / "inner"
    outer = _embedding(
        _inner_topo,
        (RunDone,),
        inner_root,
        default_export=RunDone,
    )

    result = await Runtime(tmp_path / "outer").run(outer)
    assert result.status == "finalised"
    outer_envs = list(read_record(tmp_path / "outer"))
    assert [e["kind"] for e in outer_envs].count("RunDone") == 1
    assert "Tick" not in [e["kind"] for e in outer_envs]


async def test_export_map_in_manifest_derives_from_single_source(tmp_path):
    outer = _embedding(_inner_topo, (OuterTick,), tmp_path / "inner", exports={Tick: OuterTick})

    await Runtime(tmp_path / "outer").run(outer)
    rs = next(e for e in read_record(tmp_path / "outer") if e["kind"] == "substrate.RunStarted")
    topo = rs["payload"]["topology"]
    embedded_pk = next(pk for pk in topo["producer_kinds"] if pk["kind"] == "embedded")
    assert embedded_pk["export_map"] == {"Tick": "OuterTick"}
    assert topo["exports"] == {"Tick": "OuterTick"}


class RunDone2(Struct, frozen=True):
    pass


_inner_view_failure_topo = Topology(
    producers=(_ticker,),
    views=(View(ViewName("boom"), BoomView, lambda raw: raw),),
    initial=(Initial(_ticker, input=None),),
    termination=quiescence(),
)


async def test_default_export_plus_inner_failure_no_double_signal(tmp_path):
    inner_root = tmp_path / "inner"
    outer = _embedding(
        _inner_view_failure_topo,
        (RunDone2,),
        inner_root,
        default_export=RunDone2,
    )

    await Runtime(tmp_path / "outer").run(outer)
    envs = list(read_record(tmp_path / "outer"))
    failed = [e for e in envs if e["kind"] == "substrate.ProducerFailed"]
    invalid = [e for e in envs if e["kind"] == "substrate.ProducerEmittedInvalidEvent"]
    assert len(failed) == 1
    assert invalid == []
    assert not any(e["kind"] == "RunDone2" for e in envs)


_inner_topo_named = Topology(
    producers=(_ticker,),
    initial=(Initial(_ticker, input=None),),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


async def test_missing_inner_root_is_recorded_not_uncitable(tmp_path):
    emb = Embedded.of(
        _inner_topo_named, (OuterTick,), exports={Tick: OuterTick}, name=_Kind.EMBEDDED
    )
    outer = Topology(
        producers=(emb,),
        initial=(Initial(emb, input={}),),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "outer").run(outer)
    envs = list(read_record(tmp_path / "outer"))
    failed = [e for e in envs if e["kind"] == "substrate.ProducerFailed"]
    assert len(failed) == 1
    assert "inner_root" in failed[0]["payload"]["error"]
    assert list(tmp_path.glob("**/inner-*")) == []


def test_producer_kind_reads_the_export_map_from_the_declaration_not_a_built_factory():
    built: list[str] = []

    class Spy:
        export_map = {"Tick": "OuterTick"}

        def start(self):
            built.append("start")

            async def start_fn(_input):
                yield OuterTick(n=0)

            return start_fn

    async def start_fn(_input):
        yield OuterTick(n=0)

    emb = Embedded(body=start_fn, emits=(OuterTick,), name=_Kind.EMBEDDED, substrate=Spy())
    topology = Topology(producers=(emb,), initial=(Initial(emb, input=None),))
    reg = topology.to_registration().producer_kinds["embedded"]
    assert reg.export_map == {"Tick": "OuterTick"}
    assert built == ["start"]
    reg.factory()
    assert built == ["start"]


def test_a_producer_carrying_the_old_attribute_is_not_read_for_a_map():
    async def start(_input):
        yield OuterTick(n=0)

    start.__substrate_export_map__ = {"Tick": "OuterTick"}

    plain = Producer(start, (OuterTick,), name=_Kind.EMBEDDED)
    topology = Topology(producers=(plain,), initial=(Initial(plain, input=None),))
    assert topology.to_registration().producer_kinds["embedded"].export_map is None


def test_the_declaration_derives_the_wire_map_from_struct_class_keys():
    decl = EmbeddedSubstrate(_inner_topo, exports={Tick: OuterTick})
    assert decl.export_map == {"Tick": "OuterTick"}
    assert list(decl.rules) == ["Tick"]
    carried = EmbeddedSubstrate(
        _inner_topo,
        exports={Tick: (OuterTick, lambda p: OuterTick(n=p["n"]))},
        default_export=RunDone,
    )
    assert carried.export_map == {"Tick": "OuterTick", "substrate.RunFinalised": "RunDone"}


async def test_conformance_basic_embedded_manifest_exports_and_crossing(tmp_path):
    from substrate.conformance.run_checks import BASIC, CountReached

    emb = Embedded.of(BASIC, (OuterTick,), exports={CountReached: OuterTick})
    outer = Topology(
        producers=(emb,),
        initial=(Initial(emb, {"inner_root": str(tmp_path / "inner")}),),
        termination=quiescence(),
    )
    await Runtime(tmp_path / "outer").run(outer)
    envs = list(read_record(tmp_path / "outer"))
    rs = next(e for e in envs if e["kind"] == "substrate.RunStarted")
    assert rs["payload"]["topology"]["exports"] == {"CountReached": "OuterTick"}
    assert any(e["kind"] == "OuterTick" for e in envs)
    assert not any(e["kind"] == "CountReached" for e in envs)


async def _embedded_resolved_input_and_kinds(tmp_path, input_for):
    emb = Embedded.of(_inner_topo, (OuterTick,), exports={Tick: OuterTick})
    inner_root = str(tmp_path / "inner")
    outer = Topology(
        producers=(emb,),
        initial=(Initial(emb, input_for(inner_root)),),
        termination=quiescence(),
    )
    await Runtime(tmp_path / "outer").run(outer)
    envs = list(read_record(tmp_path / "outer"))
    fired = next(e for e in envs if e["kind"] == "substrate.TriggerFired")
    return fired["payload"]["resolved_input"], [e["kind"] for e in envs if e["kind"] == "OuterTick"]


async def test_embedded_input_records_the_same_resolved_input_as_the_dict(tmp_path):
    from substrate.producer.embedded import EmbeddedInput

    typed_dir, dict_dir = tmp_path / "typed", tmp_path / "dict"
    typed_dir.mkdir()
    dict_dir.mkdir()
    typed_in, typed_kinds = await _embedded_resolved_input_and_kinds(
        typed_dir, lambda root: EmbeddedInput(inner_root=root)
    )
    dict_in, dict_kinds = await _embedded_resolved_input_and_kinds(
        dict_dir, lambda root: {"inner_root": root}
    )
    assert typed_in == {"inner_root": str(typed_dir / "inner")}
    assert list(typed_in) == ["inner_root"]
    assert typed_in == {"inner_root": dict_in["inner_root"].replace("dict", "typed")}
    assert typed_kinds == dict_kinds == ["OuterTick"] * 3


def test_inner_root_from_input_reads_the_typed_field_and_refuses_when_absent():
    import pytest

    from substrate.producer.embedded import (
        EmbeddedInput,
        InnerRootRequired,
        _inner_root_from_input,
    )

    assert str(_inner_root_from_input(EmbeddedInput(inner_root="/x/y"))) == "/x/y"
    assert str(_inner_root_from_input({"inner_root": "/x/y"})) == "/x/y"
    for bad in (EmbeddedInput(inner_root=""), {}, {"inner_root": ""}, None):
        with pytest.raises(InnerRootRequired):
            _inner_root_from_input(bad)
