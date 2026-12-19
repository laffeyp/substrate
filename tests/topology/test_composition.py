# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a Topology made of other Topologies, and the namespace that keeps two copies apart."""

from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.route import Route, Slot
from substrate.termination.recipes import finalise_on
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, Trigger
from substrate.view.standard import kind_count, producer_buffer


class Brief(Struct, frozen=True):
    topic: str


class Draft(Struct, frozen=True):
    text: str


class Verdict(Struct, frozen=True):
    text: str


class Side(StrEnum):
    LEFT = "left"
    RIGHT = "right"


async def brief(topic):
    yield Brief(topic=topic)


async def write(topic):
    yield Draft(text=topic)


async def judge(seen):
    yield Verdict(text=f"{seen['briefs']} {seen['topic']} {seen['drafts']}")


_BRIEFER = Producer(brief, (Brief,))
_WRITER = Producer(write, (Draft,))
_JUDGE = Producer(judge, (Verdict,))
_BRIEFS = kind_count(Brief)
_OWN_DRAFTS = producer_buffer(_WRITER)
_TOPIC = Slot(str, name="topic")
_PANEL = Topology(
    producers=(_WRITER, _JUDGE),
    views=(_BRIEFS, _OWN_DRAFTS),
    triggers=(
        Trigger(on=Brief, start=_WRITER, input=lambda context: context.event.topic),
        Trigger(
            on=Draft,
            start=_JUDGE,
            when=lambda context: len(context[_OWN_DRAFTS]) == 1,
            input=lambda context: {
                "briefs": context[_BRIEFS],
                "topic": context[_TOPIC],
                "drafts": len(context[_OWN_DRAFTS]),
            },
            policy=Once(),
        ),
    ),
    routes=(Route(on=Brief, into=_TOPIC, transform=lambda event: event.topic),),
)


def _briefed(*panels):
    return Topology(producers=(_BRIEFER,), initial=(Initial(_BRIEFER, "tides"),), includes=panels)


def test_a_topology_has_the_parts_of_those_it_includes():
    whole = _briefed(_PANEL)

    assert whole.producers == (_BRIEFER, _WRITER, _JUDGE)
    assert whole.triggers == whole.bus.triggers == _PANEL.triggers
    assert (whole.views, whole.routes) == (_PANEL.views, _PANEL.routes)


def test_an_included_topology_leaves_its_initial_producer_behind():
    running = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "alone"),))

    assert _briefed(running).initial == (Initial(_BRIEFER, "tides"),)


def test_two_copies_without_a_namespace_are_refused():
    with pytest.raises(ValueError, match="two Producers derive one kind"):
        _briefed(_PANEL, _PANEL)


def test_a_namespace_is_put_before_every_name_once():
    left = _PANEL.namespaced(Side.LEFT)

    assert [producer.kind for producer in left.producers] == ["left-write", "left-judge"]
    assert [view.wire_name for view in left.views] == [
        "left-kind-count-brief",
        "left-producer-buffer-write",
    ]
    assert left.views[1].producers == {"left-write"}
    assert [trigger.id for trigger in left.triggers] == [
        "left-write-on-brief",
        "left-judge-on-draft",
    ]
    assert [route.id for route in left.routes] == ["left-topic-on-brief"]


def test_a_namespaced_topology_is_a_part_without_a_start_or_an_end():
    running = Topology(
        producers=(_WRITER,),
        initial=(Initial(_WRITER, "alone"),),
        termination=finalise_on("Draft"),
        baseline={"seed": 3},
    )

    left = running.namespaced(Side.LEFT)

    assert (left.initial, left.termination, left.baseline) == ((), None, {})


async def test_a_copy_reads_its_own_empty_slot_and_not_the_one_outside(tmp_path):
    asks_at_once = Trigger(
        on=Brief,
        start=_JUDGE,
        input=lambda context: {"briefs": 1, "topic": context[_TOPIC], "drafts": 0},
    )
    late = Route(on=Verdict, into=_TOPIC, transform=lambda event: event.text)
    copy = Topology(producers=(_JUDGE,), triggers=(asks_at_once,), routes=(late,))
    whole = Topology(
        producers=(_BRIEFER,),
        initial=(Initial(_BRIEFER, "tides"),),
        routes=_PANEL.routes,
        includes=(copy.namespaced(Side.LEFT),),
    )

    await whole.run(tmp_path)

    verdicts = [frame["payload"] for frame in read_record(tmp_path) if frame["kind"] == "Verdict"]
    assert verdicts == [{"text": "1 None 0"}]


async def test_two_namespaced_copies_run_side_by_side(tmp_path):
    whole = _briefed(_PANEL.namespaced(Side.LEFT), _PANEL.namespaced(Side.RIGHT))

    result = await whole.run(tmp_path)

    assert result.status == "finalised"
    verdicts = {
        frame["producer"]["kind"]: frame["payload"]["text"]
        for frame in read_record(tmp_path)
        if frame["kind"] == "Verdict"
    }
    assert verdicts == {"left-judge": "1 tides 1", "right-judge": "1 tides 1"}
