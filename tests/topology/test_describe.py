# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the `TopologyManifest` a Topology gives as its own description."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Annotated

from msgspec import Meta, Struct

from substrate.event.lifecycle import (
    Fingerprint,
    RouteManifest,
    TopologyManifest,
    TriggerManifest,
)
from substrate.producer.producer import Body, Producer
from substrate.producer.topology_producer import Export, topology_producer
from substrate.route import Route, Slot
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, Trigger
from substrate.view.standard import kind_buffer


class Ping(Struct, frozen=True):
    n: int


class Pong(Struct, frozen=True):
    n: Annotated[int, Meta(description="the number the Ping held")]


async def serve(_: None, /) -> AsyncIterator[Ping]:
    yield Ping(1)


async def answer(ping: Ping, /) -> AsyncIterator[Pong]:
    yield Pong(ping.n)


def _describe(topology: Topology) -> TopologyManifest:
    return topology.manifest(topology.bodies_for_run())


def test_a_description_names_every_part_of_the_topology() -> None:
    server = Producer(serve, (Ping,), deterministic=True)
    answerer = Producer(answer, (Pong,), author_version="2.1", schema_version=3)
    topology = Topology(
        producers=(server, answerer),
        views=(kind_buffer(Pong), kind_buffer(Ping)),
        triggers=(
            Trigger(on=(Pong, Ping), start=answerer, input=lambda c: c.event, policy=Once()),
            Trigger(on=Ping, start=server, input=lambda c: None),
        ),
        routes=(Route(on=Ping, into=Slot(int, name="latest"), transform=lambda ping: ping.n),),
        initial=(Initial(server, None),),
    )

    manifest = _describe(topology)

    assert [(kind.kind, kind.schema_version) for kind in manifest.producer_kinds] == [
        ("serve", 1),
        ("answer", 3),
    ]
    assert [kind.deterministic for kind in manifest.producer_kinds] == [True, False]
    assert [kind.fingerprint for kind in manifest.producer_kinds] == [
        Fingerprint(qualname="serve", author_version=None),
        Fingerprint(qualname="answer", author_version="2.1"),
    ]
    assert manifest.triggers == [
        TriggerManifest(
            id="answer-on-pong-ping",
            subscription=["Ping", "Pong"],
            firing_policy="Once",
            starts="answer",
        ),
        TriggerManifest(
            id="serve-on-ping", subscription=["Ping"], firing_policy="PerEvent", starts="serve"
        ),
    ]
    assert manifest.routes == [RouteManifest(id="latest-on-ping", slot="latest")]
    assert manifest.views == ["kind-buffer-ping", "kind-buffer-pong"]
    assert manifest.policies == ["quiescence"]
    assert manifest.exports == {}
    assert manifest.initial_producers == ["serve"]


def test_a_described_schema_leaves_out_descriptions() -> None:
    answerer = Producer(answer, (Pong,))
    topology = Topology(producers=(answerer,), initial=(Initial(answerer, Ping(0)),))

    (described,) = _describe(topology).producer_kinds

    assert described.schemas["Pong"]["$defs"]["Pong"] == {
        "title": "Pong",
        "type": "object",
        "properties": {"n": {"type": "integer"}},
        "required": ["n"],
    }


def test_an_embedded_topology_is_described_with_its_exports() -> None:
    server = Producer(serve, (Ping,))
    inner = Topology(producers=(server,), initial=(Initial(server, None),))
    composed = topology_producer(
        inner,
        (Export(Ping, Pong, lambda ping: Pong(n=ping.n)),),
        record_root=lambda _: ".",
    )
    topology = Topology(producers=(composed,), initial=(Initial(composed, {}),))

    manifest = _describe(topology)

    assert manifest.producer_kinds[0].export_map == {"Ping": "Pong"}
    assert manifest.exports == {"Ping": "Pong"}


def test_a_producer_with_state_is_described_by_the_body_built_for_the_run() -> None:
    built: list[str] = []

    def make_body() -> Body[Ping, Pong]:
        built.append("body")
        return answer

    stateful = Producer(serve, (Pong,), state=make_body)
    topology = Topology(producers=(stateful,), initial=(Initial(stateful, None),))

    (described,) = _describe(topology).producer_kinds

    assert described.kind == "serve"
    assert described.fingerprint.qualname == "answer"
    assert built == ["body"]
