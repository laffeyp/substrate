# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""TopologyBuilder declaration snapshots and direct-construction record equivalence."""

from collections.abc import AsyncIterator
from dataclasses import replace
from pathlib import Path
from types import MappingProxyType

import pytest
from msgspec import Struct

from substrate import (
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
    Initial,
    Once,
    Producer,
    Route,
    Runtime,
    Slot,
    Topology,
    TopologyBuilder,
    Trigger,
    all_completed,
    all_divergences,
    kind_buffer,
    quiescence,
    read_record,
)
from substrate.topology import TopologyBuilder as PackageTopologyBuilder


class Number(Struct, frozen=True):
    value: int


class Doubled(Struct, frozen=True):
    value: int


class Outside(Struct, frozen=True):
    pass


class OutsideLater(Struct, frozen=True):
    pass


_TUPLE_FIELDS = ("producers", "views", "triggers", "routes", "initial", "external")


@pytest.fixture
def direct() -> Topology:
    async def source(value: int, /) -> AsyncIterator[Number]:
        yield Number(value)

    async def echo(value: int, /) -> AsyncIterator[Doubled]:
        yield Doubled(value)

    producer = Producer(source, (Number,), deterministic=True)
    consumer = Producer(echo, (Doubled,), deterministic=True)
    numbers = kind_buffer(Number)
    doubled = Slot(int, name="doubled")
    return Topology(
        producers=(producer, consumer),
        views=(numbers,),
        triggers=(
            Trigger(
                on=Number,
                start=consumer,
                when=lambda context: context[numbers] == (context.event,),
                input=lambda context: context[doubled] or 0,
                policy=Once(),
            ),
        ),
        routes=(Route(on=Number, into=doubled, transform=lambda event: event.value * 2),),
        initial=(Initial(producer, 3),),
        external=(Outside,),
        termination=all_completed(),
        baseline={"seed": 3},
    )


def _builder(direct: Topology) -> TopologyBuilder:
    builder = TopologyBuilder()
    for producer in direct.producers:
        assert builder.add_producer(producer) is producer
    for view in direct.views:
        assert builder.add_view(view) is view
    for trigger in direct.triggers:
        assert builder.add_trigger(trigger) is trigger
    for route in direct.routes:
        assert builder.add_route(route) is route
    for initial in direct.initial:
        assert builder.add_initial(initial) is initial
    for event_type in direct.external:
        assert builder.add_external(event_type) is event_type
    assert builder.set_termination(quiescence()) is builder
    assert builder.set_termination(direct.termination) is builder
    assert builder.set_baseline(direct.baseline) is builder
    return builder


def test_repeated_builds_snapshot_pieces_and_baseline(direct: Topology) -> None:
    assert TopologyBuilder is PackageTopologyBuilder
    builder = _builder(direct)
    assert not hasattr(builder, "run")
    assert not hasattr(builder, "to_registration")

    baseline = dict(direct.baseline)
    assert builder.set_baseline(MappingProxyType(baseline)) is builder
    baseline["seed"] = 99
    first = builder.build()
    repeated = builder.build()
    assert type(first) is Topology
    assert first is not repeated
    assert first == repeated == direct
    assert first.termination is repeated.termination is direct.termination
    assert first.baseline is not repeated.baseline

    for field in _TUPLE_FIELDS:
        expected = getattr(direct, field)
        first_pieces = getattr(first, field)
        repeated_pieces = getattr(repeated, field)
        assert isinstance(first_pieces, tuple)
        assert isinstance(repeated_pieces, tuple)
        assert first_pieces is not repeated_pieces
        for original, left, right in zip(expected, first_pieces, repeated_pieces, strict=True):
            assert original is left is right

    first.baseline["seed"] = 7
    assert repeated.baseline == builder.build().baseline == {"seed": 3}
    assert builder.set_baseline({"replacement": 11}) is builder
    policy = quiescence()
    assert builder.set_termination(policy) is builder

    producer = builder.add_producer(replace(direct.producers[0], key="later"))
    view = builder.add_view(kind_buffer(Doubled))
    trigger = builder.add_trigger(replace(direct.triggers[0], namespace="later"))
    route = builder.add_route(replace(direct.routes[0], name="later"))
    initial = builder.add_initial(Initial(producer, 5))
    external = builder.add_external(OutsideLater)
    expanded = builder.build()

    for field, added in zip(
        _TUPLE_FIELDS, (producer, view, trigger, route, initial, external), strict=True
    ):
        expected = getattr(direct, field)
        assert getattr(first, field) == getattr(repeated, field) == expected
        expanded_pieces = getattr(expanded, field)
        assert expanded_pieces == (*expected, added)
        assert expanded_pieces[-1] is added
    assert expanded.termination is policy
    assert first.termination is repeated.termination is direct.termination
    assert expanded.baseline == {"replacement": 11}
    assert first.baseline == {"seed": 7}
    assert repeated.baseline == direct.baseline == {"seed": 3}


def test_build_uses_topology_validation(direct: Topology) -> None:
    source, echo = direct.producers
    builder = TopologyBuilder()
    builder.add_producer(source)
    builder.add_trigger(direct.triggers[0])
    builder.add_initial(direct.initial[0])

    with pytest.raises(ValueError, match="starts undeclared producer echo") as direct_error:
        Topology(producers=(source,), triggers=direct.triggers, initial=direct.initial)
    with pytest.raises(ValueError) as builder_error:
        builder.build()
    assert builder_error.type is direct_error.type
    assert builder_error.value.args == direct_error.value.args

    assert builder.add_producer(echo) is echo
    assert builder.build().producers == (source, echo)


async def test_builder_records_match_direct_and_repeated_builds(
    tmp_path: Path, direct: Topology
) -> None:
    builder = _builder(direct)
    records = []
    for name, declaration in (
        ("direct", direct),
        ("built", builder.build()),
        ("repeated", builder.build()),
    ):
        root = tmp_path / name
        result = await Runtime(root, budget_us=10_000).run(declaration)
        assert result.status == "finalised"
        frames = list(read_record(root))
        assert frames[0]["kind"] == RUN_STARTED
        assert frames[-1]["kind"] == RUN_FINALISED
        number, doubled = [frame for frame in frames if frame["kind"] in {"Number", "Doubled"}]
        (fired,) = [
            frame
            for frame in frames
            if frame["kind"] == TRIGGER_FIRED and frame["payload"]["trigger_id"] != "__initial__"
        ]
        assert number["seq"] < fired["seq"] < doubled["seq"]
        assert number["kind"] == "Number"
        assert number["payload"] == {"value": 3}
        assert number["producer"]["kind"] == "source"
        assert fired["payload"]["trigger_id"] == "echo-on-number"
        assert fired["payload"]["factory"] == "echo"
        assert fired["payload"]["resolved_input"] == 6
        assert doubled["kind"] == "Doubled"
        assert doubled["payload"] == {"value": 6}
        assert doubled["producer"]["kind"] == "echo"
        assert doubled["producer"]["instance"] == fired["payload"]["instance"]
        assert doubled["producer"]["parent"] == number["producer"]["instance"]
        records.append(frames)

    original, *built_records = records
    for built in built_records:
        assert all_divergences(original, built, {}) == []
        assert [(frame["seq"], frame["schema"]) for frame in original] == [
            (frame["seq"], frame["schema"]) for frame in built
        ]
