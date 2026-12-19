# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the Bus resolves what a Producer emitted against what the Producer declared."""

import msgspec
import pytest
from msgspec import Struct

from substrate.bus.resolution import Emission, resolve
from substrate.event import ProducerRef
from substrate.event.kinds import PRODUCER_EMITTED_INVALID
from substrate.producer.producer import Producer
from substrate.record.record_reader import resolve_blob_payload
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, RecordWriter


class Draft(Struct, frozen=True):
    text: object


class Stray(Struct, frozen=True):
    text: str


async def writer(_input):
    yield Draft(text="a")


_PRODUCERS = {"writer": Producer(writer, (Draft,), schema_version=4)}
_WRITER = ProducerRef(kind="writer", instance="01W")


@pytest.fixture
def record(tmp_path):
    record_writer = RecordWriter(tmp_path)
    yield record_writer
    record_writer.close()


def test_a_declared_event_is_recorded_under_its_kind_and_schema_version(record):
    resolved = resolve(_PRODUCERS, record, Emission(_WRITER, Draft(text="a")))

    assert (resolved.kind, resolved.schema) == ("Draft", "Draft@4")
    assert resolved.producer == _WRITER
    assert resolved.recorded_payload == resolved.live_payload == {"text": "a"}


def test_a_large_event_is_recorded_as_a_blob_and_stays_whole_in_the_run(record, tmp_path):
    text = "x" * BLOB_THRESHOLD_BYTES

    resolved = resolve(_PRODUCERS, record, Emission(_WRITER, Draft(text=text)))

    assert resolved.live_payload == {"text": text}
    assert resolve_blob_payload(resolved.recorded_payload, tmp_path) == {"text": text}


@pytest.mark.parametrize(
    ("producer", "emitted", "reason"),
    [
        (_WRITER, Stray(text="a"), "unknown_kind"),
        (_WRITER, {"text": "a"}, "unknown_kind"),
        (ProducerRef(kind="reader", instance="01R"), Draft(text="a"), "unknown_kind"),
        (_WRITER, msgspec.defstruct("Draft", [("text", str)])(text="a"), "schema_violation"),
        (_WRITER, Draft(text=float("nan")), "non_canonical_value"),
    ],
)
def test_an_event_that_breaks_the_declaration_is_recorded_as_invalid(
    record, producer, emitted, reason
):
    resolved = resolve(_PRODUCERS, record, Emission(producer, emitted))

    assert resolved.kind == PRODUCER_EMITTED_INVALID
    assert resolved.live_payload["reason"] == reason
    assert resolved.live_payload["producer"]["kind"] == producer.kind
