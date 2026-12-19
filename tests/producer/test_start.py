# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the start of a Producer instance: what is recorded and what the body is given."""

import pytest
from msgspec import UNSET, Struct

from substrate.encoding import content_hash
from substrate.event import ProducerRef
from substrate.exceptions import InputTypeError
from substrate.producer.start import prepare_start
from substrate.record.record_reader import resolve_blob_payload
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, RecordWriter


class Question(Struct, frozen=True):
    text: str


@pytest.fixture
def record(tmp_path):
    writer = RecordWriter(tmp_path)
    yield writer
    writer.close()


def _start(record, given, parent=None):
    return prepare_start(
        record, "judge", given, trigger_id="judge-on-question", firing_key=3, parent=parent
    )


@pytest.mark.parametrize(
    ("given", "recorded"), [(None, None), ({"n": 1}, {"n": 1}), (Question("why"), {"text": "why"})]
)
def test_a_start_records_its_input_and_gives_the_body_a_copy(record, given, recorded):
    start = _start(record, given)

    assert start.fired.resolved_input == recorded
    assert start.fired.input_blob is UNSET
    assert start.fired.input_sha256 == content_hash(given)
    assert start.input == given


def test_the_body_does_not_share_its_input_with_the_caller(record):
    given = {"notes": ["first"]}

    start = _start(record, given)
    given["notes"].append("second")

    assert start.input == {"notes": ["first"]}


def test_a_large_input_is_recorded_as_a_blob(record, tmp_path):
    given = "x" * BLOB_THRESHOLD_BYTES

    start = _start(record, given)

    assert start.fired.resolved_input is UNSET
    assert resolve_blob_payload(start.fired.input_blob, tmp_path) == given


def test_a_start_names_its_producer_by_the_recorded_instance(record):
    start = _start(record, None, parent="01PARENT")

    assert start.producer == ProducerRef(
        kind="judge", instance=start.fired.instance, parent="01PARENT"
    )


@pytest.mark.parametrize("given", [b"raw", float("nan")])
def test_an_input_that_cannot_be_recorded_is_refused(record, given):
    with pytest.raises(InputTypeError):
        _start(record, given)
