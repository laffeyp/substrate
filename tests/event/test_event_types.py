# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the Event, ProducerRef and BlobRef types."""

import msgspec
import pytest

from substrate.event import BlobRef, Event, ProducerRef


def _event(producer=None):
    return Event(
        seq=3,
        kind="CountReached",
        schema="CountReached@1",
        producer=producer,
        t=0.2,
        payload={"n": 1},
    )


def test_an_event_names_the_producer_that_emitted_it():
    event = _event(ProducerRef(kind="counter", instance="01ABC", parent=None))

    assert event.producer.kind == "counter"
    assert (event.seq, event.payload) == (3, {"n": 1})


def test_an_event_of_the_run_itself_has_no_producer():
    assert _event().producer is None


def test_an_event_cannot_be_changed():
    event = _event()

    with pytest.raises(AttributeError):
        event.seq = 2


def test_a_blob_reference_holds_the_size_of_the_blob():
    assert BlobRef(sha256="sha256:" + "0" * 64, bytes=2048).bytes == 2048


def test_a_reference_with_a_field_of_the_wrong_type_is_not_decoded():
    with pytest.raises(msgspec.ValidationError, match="instance"):
        msgspec.json.decode(b'{"kind":"counter","instance":123}', type=ProducerRef)
