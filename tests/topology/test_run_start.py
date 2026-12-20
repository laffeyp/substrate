# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the start of a Producer without a Trigger and what a resumed run takes back."""

import pytest
from msgspec import Struct

from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.event.lifecycle import INITIAL_TRIGGER_ID, InputBuildFailed
from substrate.exceptions import RegistrationError
from substrate.producer.producer import Producer
from substrate.producer.start import ProducerStart
from substrate.record.record_writer import RecordWriter
from substrate.topology.run_start import (
    RestoredRun,
    initial_start,
    prepare_outside_start,
    restore_run,
)
from substrate.topology.topology import Initial


class Topic(Struct, frozen=True):
    name: str


async def writer(_input):
    yield None


_WRITER = Producer(writer, ())


@pytest.fixture
def record(tmp_path):
    record_writer = RecordWriter(tmp_path)
    yield record_writer
    record_writer.close()


def _frames(*kinds_and_payloads):
    return [
        {"seq": seq, "kind": kind, "payload": payload}
        for seq, (kind, payload) in enumerate(kinds_and_payloads)
    ]


def test_an_initial_producer_starts_under_the_initial_trigger(record):
    start = initial_start(record, Initial(_WRITER, {"topic": "tides"}))

    assert isinstance(start, ProducerStart)
    assert start.fired.trigger_id == start.fired.firing_key == INITIAL_TRIGGER_ID
    assert start.producer.kind == "writer"
    assert start.input == {"topic": "tides"}


def test_an_initial_input_that_cannot_be_recorded_is_a_recorded_failure(record):
    failed = initial_start(record, Initial(_WRITER, object()))

    assert isinstance(failed, InputBuildFailed)
    assert failed.trigger_id == INITIAL_TRIGGER_ID
    assert "InputTypeError" in failed.error


def test_a_start_from_outside_is_the_start_of_an_initial_producer(record):
    start = prepare_outside_start(record, Initial(_WRITER, {"topic": "tides"}))

    assert start.fired.trigger_id == start.fired.firing_key == INITIAL_TRIGGER_ID
    assert start.producer.kind == "writer"
    assert start.input == {"topic": "tides"}


@pytest.mark.parametrize("given", [object(), float("nan"), Topic(name=1)])
def test_an_outside_input_that_cannot_be_recorded_is_refused_by_name(record, given):
    with pytest.raises(RegistrationError, match='the input of "writer" cannot be recorded'):
        prepare_outside_start(record, Initial(_WRITER, given))


def test_an_empty_record_restores_nothing():
    assert restore_run([]) == RestoredRun()


def test_a_run_is_restored_from_the_latest_run_of_the_record():
    frames = _frames(
        (RUN_STARTED, {"run_id": "first"}),
        ("Draft", {}),
        (RUN_FINALISED, {}),
        (RUN_STARTED, {"run_id": "second", "name": "essay"}),
        ("Draft", {}),
        ("Draft", {}),
    )

    assert restore_run(frames) == RestoredRun(
        run_id="second",
        name="essay",
        is_finalised=False,
        counts={RUN_STARTED: 1, "Draft": 2},
    )


def test_a_finalised_run_is_restored_as_finalised():
    frames = _frames((RUN_STARTED, {"run_id": "only"}), (RUN_FINALISED, {}))

    restored = restore_run(frames)

    assert restored.is_finalised
    assert restored.run_id == "only"
