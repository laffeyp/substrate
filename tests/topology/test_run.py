# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a Topology runs itself into a record, again, with options, and after a pause."""

from msgspec import Struct

from substrate.event.kinds import RUN_STARTED
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.policy import quiescence
from substrate.termination.recipes import any_of, pause_await_input
from substrate.topology.topology import Initial, Topology


class Line(Struct, frozen=True):
    text: str


class Approved(Struct, frozen=True):
    by: str


async def write(topic):
    for text in ("first", "second"):
        yield Line(text=f"{topic}: {text}")


async def approve(approval):
    yield approval


_APPROVER = Producer(approve, (Approved,))


class Essay(Topology):
    def __init__(self, topic, termination=None):
        writer = Producer(write, (Line,))
        super().__init__(
            producers=(writer, _APPROVER),
            initial=(Initial(writer, topic),),
            termination=termination,
        )


def _payloads(root, kind):
    return [frame["payload"] for frame in read_record(root) if frame["kind"] == kind]


async def test_a_named_topology_runs_itself_into_its_record(tmp_path):
    result = await Essay("tides").run(tmp_path, name="tides-essay")

    assert result.status == "finalised"
    assert result.record_root == str(tmp_path)
    assert _payloads(tmp_path, "Line") == [{"text": "tides: first"}, {"text": "tides: second"}]
    assert _payloads(tmp_path, RUN_STARTED)[0]["name"] == "tides-essay"


async def test_one_topology_runs_again_into_another_record(tmp_path):
    essay = Essay("tides")

    first = await essay.run(tmp_path / "first")
    second = await essay.run(tmp_path / "second")

    assert first.run_id != second.run_id
    assert _payloads(tmp_path / "first", "Line") == _payloads(tmp_path / "second", "Line")


async def test_a_run_is_recorded_with_the_options_it_was_given(tmp_path):
    await Essay("tides").run(tmp_path, admission=1, budget_us=500)

    config = _payloads(tmp_path, RUN_STARTED)[0]["config"]
    assert (config["admission"], config["budget_us"], config["hysteresis_k"]) == (1, 500, 3)


async def test_a_paused_topology_resumes_with_the_producer_it_is_given(tmp_path):
    def waits(context):
        return context.counts("Line") == 2 and context.counts("Approved") == 0

    essay = Essay("tides", any_of(pause_await_input(waits, "Approved"), quiescence()))

    paused = await essay.run(tmp_path, persistent=True)
    resumed = await essay.resume(tmp_path, Initial(_APPROVER, Approved(by="ada")))

    assert (paused.status, resumed.status) == ("paused", "finalised")
    assert resumed.run_id == paused.run_id
    assert _payloads(tmp_path, "Approved") == [{"by": "ada"}]
