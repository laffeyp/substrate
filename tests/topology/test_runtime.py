# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what reaches a run from outside: a Producer, a resumption, and an interrupt."""

import asyncio
import threading

import pytest
from msgspec import Struct

from substrate.event.kinds import INPUT_BUILD_FAILED, PRODUCER_CANCELLED, TERMINATION_MATCHED
from substrate.exceptions import RegistrationError
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.recipes import (
    any_of,
    cancel_all_others,
    finalise_on,
    pause_await_input,
)
from substrate.termination.policy import quiescence
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger


class Drafted(Struct, frozen=True):
    words: int


class Approved(Struct, frozen=True):
    by: str


class Published(Struct, frozen=True):
    by: str


class InterruptRequested(Struct, frozen=True):
    by: str


async def draft(_input):
    await asyncio.sleep(0.05)
    yield Drafted(words=100)


async def approve(approval):
    yield approval


async def publish(approval):
    yield Published(by=approval.by)


_DRAFTER = Producer(draft, (Drafted,))
_APPROVER = Producer(approve, (Approved,))
_PUBLISHER = Producer(publish, (Published,))


def _publishing(termination=None):
    return Topology(
        producers=(_DRAFTER, _APPROVER, _PUBLISHER),
        triggers=(Trigger(on=Approved, start=_PUBLISHER, input=lambda context: context.event),),
        initial=(Initial(_DRAFTER, None),),
        termination=termination or quiescence(),
    )


def _is_waiting(context):
    return context.counts("Drafted") == 1 and context.counts("Approved") == 0


def _is_interrupt(context):
    return context.event is not None and context.event.kind == "InterruptRequested"


def _events(root):
    return [frame for frame in read_record(root) if not frame["kind"].startswith("substrate.")]


async def test_a_producer_started_from_outside_is_recorded_and_triggers(tmp_path):
    runtime = Runtime(tmp_path)

    async def approve_while_it_runs():
        while not runtime.is_running():
            await asyncio.sleep(0)
        runtime.start_producer(Initial(_APPROVER, Approved(by="ada")))

    result, _ = await asyncio.gather(runtime.run(_publishing()), approve_while_it_runs())

    assert result.status == "finalised"
    by_kind = {frame["kind"]: frame for frame in _events(tmp_path)}
    assert by_kind["Approved"]["producer"]["kind"] == "approve"
    assert by_kind["Published"]["payload"] == {"by": "ada"}


async def _call_while_it_runs(runtime, call):
    async def call_once_it_runs():
        while not runtime.is_running():
            await asyncio.sleep(0)
        return call()

    _, returned = await asyncio.gather(runtime.run(_publishing()), call_once_it_runs())
    return returned


async def test_a_producer_started_from_outside_is_found_by_its_instance(tmp_path):
    runtime = Runtime(tmp_path)

    instance = await _call_while_it_runs(
        runtime, lambda: runtime.start_producer(Initial(_APPROVER, Approved(by="ada")))
    )

    emitted = [
        frame["kind"] for frame in _events(tmp_path) if frame["producer"]["instance"] == instance
    ]
    assert emitted == ["Approved"]


async def test_an_outside_input_that_cannot_be_recorded_is_refused_to_the_caller(tmp_path):
    runtime = Runtime(tmp_path)

    def start_with_an_object():
        with pytest.raises(RegistrationError, match='the input of "approve" cannot be recorded'):
            runtime.start_producer(Initial(_APPROVER, object()))

    await _call_while_it_runs(runtime, start_with_an_object)

    assert INPUT_BUILD_FAILED not in [frame["kind"] for frame in read_record(tmp_path)]


async def test_an_outside_input_of_a_reserved_kind_is_refused_to_the_caller(tmp_path):
    runtime = Runtime(tmp_path)

    class Forged(Struct, frozen=True):
        by: str

    Forged.__name__ = "substrate.Forged"

    def start_with_a_reserved_kind():
        with pytest.raises(RegistrationError, match="reserved"):
            runtime.start_producer(Initial(_APPROVER, Forged(by="eve")))

    await _call_while_it_runs(runtime, start_with_a_reserved_kind)

    assert "substrate.Forged" not in [frame["kind"] for frame in read_record(tmp_path)]


async def test_a_producer_can_be_started_from_another_thread(tmp_path):
    runtime = Runtime(tmp_path)

    async def approve_from_a_thread():
        while not runtime.is_running():
            await asyncio.sleep(0)
        loop = asyncio.get_running_loop()
        worker = threading.Thread(
            target=lambda: loop.call_soon_threadsafe(
                runtime.start_producer, Initial(_APPROVER, Approved(by="ada"))
            )
        )
        worker.start()
        worker.join()

    await asyncio.gather(runtime.run(_publishing()), approve_from_a_thread())

    assert {"by": "ada"} in [
        frame["payload"] for frame in _events(tmp_path) if frame["kind"] == "Published"
    ]


def test_a_producer_cannot_be_started_before_the_run(tmp_path):
    runtime = Runtime(tmp_path)

    with pytest.raises(RuntimeError, match="no live state"):
        runtime.start_producer(Initial(_APPROVER, Approved(by="ada")))


async def test_a_paused_run_goes_on_with_the_producer_it_is_given(tmp_path):
    topology = _publishing(any_of(pause_await_input(_is_waiting, "Approved"), quiescence()))

    paused = await Runtime(tmp_path, persistent=True).run(topology)
    resumed = await Runtime(tmp_path, persistent=True).resume_with(
        topology, Initial(_APPROVER, Approved(by="ada"))
    )

    assert (paused.status, resumed.status) == ("paused", "finalised")
    assert resumed.run_id == paused.run_id
    assert [frame["kind"] for frame in _events(tmp_path)] == ["Drafted", "Approved", "Published"]
    seqs = [frame["seq"] for frame in read_record(tmp_path)]
    assert seqs == list(range(len(seqs)))


async def test_a_run_resumed_with_an_input_it_cannot_record_is_paused_again(tmp_path):
    topology = _publishing(any_of(pause_await_input(_is_waiting, "Approved"), quiescence()))
    await Runtime(tmp_path, persistent=True).run(topology)

    resumed = await Runtime(tmp_path, persistent=True).resume_with(
        topology, Initial(_APPROVER, object())
    )

    assert resumed.status == "paused"
    kinds = [frame["kind"] for frame in read_record(tmp_path)]
    assert kinds[-2:] == [INPUT_BUILD_FAILED, TERMINATION_MATCHED]


async def test_an_undeclared_producer_cannot_resume_a_run(tmp_path):
    stranger = Producer(approve, (Approved,), key="stranger")

    with pytest.raises(RegistrationError, match="unknown Producer kind"):
        await Runtime(tmp_path, persistent=True).resume_with(
            _publishing(), Initial(stranger, Approved(by="eve"))
        )


@pytest.mark.timeout(15)
async def test_an_event_from_a_producer_that_stays_running_cancels_another(tmp_path):
    requests = asyncio.Queue()
    has_begun = asyncio.Event()

    async def listen(_input):
        while True:
            yield await requests.get()

    async def work(_input):
        has_begun.set()
        await asyncio.Event().wait()
        yield Drafted(words=0)

    async def interrupt_once_it_works():
        await has_begun.wait()
        requests.put_nowait(InterruptRequested(by="ada"))

    listener = Producer(listen, (InterruptRequested,))
    worker = Producer(work, (Drafted,))
    topology = Topology(
        producers=(listener, worker),
        initial=(Initial(listener, None), Initial(worker, None)),
        termination=any_of(cancel_all_others(_is_interrupt), finalise_on(PRODUCER_CANCELLED)),
    )

    result, _ = await asyncio.gather(topology.run(tmp_path), interrupt_once_it_works())

    assert result.status == "finalised"
    cancelled = [
        frame["payload"] for frame in read_record(tmp_path) if frame["kind"] == PRODUCER_CANCELLED
    ]
    assert [(end["producer"]["kind"], end["cause"]) for end in cancelled] == [("work", "policy")]


async def test_a_runtime_drives_one_run(tmp_path):
    runtime = Runtime(tmp_path)
    await runtime.run(_publishing())

    with pytest.raises(RuntimeError, match="single-use"):
        await runtime.run(_publishing())
