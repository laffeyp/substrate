# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a declared Producer runs and that the run manifest names its own body."""

import json

import pytest
from msgspec import Struct

from substrate.event.kinds import RUN_STARTED
from substrate.producer.definition import ProducerFactory
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Tick(Struct, frozen=True):
    n: int


async def _ticker(_input):
    for n in (1, 2):
        yield Tick(n=n)


@pytest.fixture
async def frames(tmp_path):
    ticker = Producer(_ticker, (Tick,))
    await Topology(producers=(ticker,), initial=(Initial(ticker, None),)).run(tmp_path)
    return list(read_record(tmp_path))


def test_the_old_name_of_a_factory_of_bodies_is_public():
    def make() -> object:
        return _ticker

    factory: ProducerFactory = make

    assert factory() is _ticker


async def test_a_declared_producer_records_the_events_of_its_body(frames):
    assert [frame["payload"]["n"] for frame in frames if frame["kind"] == "Tick"] == [1, 2]


async def test_the_manifest_names_the_body_itself(frames):
    (started,) = [frame["payload"] for frame in frames if frame["kind"] == RUN_STARTED]
    described = json.dumps(started, default=str)

    assert "_ticker" in described
    assert "_factory" not in described
