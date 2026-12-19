# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that an event from outside a run is recorded and checked as a Producer's event."""

import asyncio
from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    TERMINATION_MATCHED,
)
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.recipes import pause_await_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger


class Message(Struct, frozen=True):
    text: str


class Stray(Struct, frozen=True):
    text: str


class Reply(Struct, frozen=True):
    text: str


class _Name(StrEnum):
    OPERATOR = "operator"


async def wait(_input):
    await asyncio.sleep(0.1)
    return
    yield


async def reply(message):
    yield Reply(text=message.text.upper())


_WAITER = Producer(wait, ())
_REPLIER = Producer(reply, (Reply,))
_MESSAGES = input_producer(Message)
_CHAT = Topology(
    producers=(_WAITER, _REPLIER, _MESSAGES),
    triggers=(Trigger(on=Message, start=_REPLIER, input=lambda context: context.event),),
    initial=(Initial(_WAITER, None),),
)


async def _run_and_send(root, *events):
    runtime = Runtime(root)

    async def send():
        while not runtime.is_running():
            await asyncio.sleep(0)
        for event in events:
            runtime.start_producer(Initial(_MESSAGES, event))

    result, _ = await asyncio.gather(runtime.run(_CHAT), send())
    assert result.status == "finalised"
    return list(read_record(root))


async def test_outside_events_are_recorded_in_order_and_fire_triggers(tmp_path):
    frames = await _run_and_send(tmp_path, Message(text="one"), Message(text="two"))

    messages = [frame for frame in frames if frame["kind"] == "Message"]
    assert [frame["payload"]["text"] for frame in messages] == ["one", "two"]
    assert {frame["producer"]["kind"] for frame in messages} == {"input-message"}
    replies = {frame["payload"]["text"] for frame in frames if frame["kind"] == "Reply"}
    assert replies == {"ONE", "TWO"}


async def test_an_outside_event_that_is_not_declared_is_recorded_as_invalid(tmp_path):
    frames = await _run_and_send(tmp_path, Stray(text="one"))

    (invalid,) = [frame for frame in frames if frame["kind"] == PRODUCER_EMITTED_INVALID]
    assert invalid["payload"]["reason"] == "unknown_kind"
    assert "Stray" not in {frame["kind"] for frame in frames}


def _awaits_a_reply(context):
    return context.counts(PRODUCER_COMPLETED) >= 1 and context.counts("Reply") == 0


async def test_an_event_nothing_answers_is_recorded_and_the_run_is_paused_again(tmp_path):
    listening = Topology(
        producers=(_WAITER, _MESSAGES),
        initial=(Initial(_WAITER, None),),
        termination=pause_await_input(_awaits_a_reply, "Reply"),
    )
    await listening.run(tmp_path, persistent=True)

    resumed = await listening.resume(tmp_path, Initial(_MESSAGES, Message(text="noted")))

    assert resumed.status == "paused"
    event, pause = list(read_record(tmp_path))[-2:]
    assert (event["kind"], event["payload"]) == ("Message", {"text": "noted"})
    assert pause["kind"] == TERMINATION_MATCHED


@pytest.mark.parametrize(
    ("producer", "kind"),
    [
        (input_producer(Message), "input-message"),
        (input_producer(Message, Reply), "input-message-reply"),
        (input_producer(Message, name=_Name.OPERATOR), "operator"),
    ],
)
def test_an_input_producer_is_named_for_its_events_unless_a_name_is_given(producer, kind):
    assert producer.kind == kind
