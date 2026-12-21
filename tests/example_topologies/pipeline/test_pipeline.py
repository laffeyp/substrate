# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the pipeline retries, escalates, pauses for the operator and goes on."""

import asyncio

from msgspec import Struct

from example_topologies.pipeline import (
    OPERATOR,
    Faults,
    Pipeline,
    Recovered,
    RetryExhausted,
    Transformed,
    operator_override,
)
from example_topologies.pipeline.ci_configuration import FAULTS, OVERRIDE, ROWS
from substrate import Initial, Producer, Topology, assert_replayable, read_record
from substrate.event.lifecycle import (
    InjectionApplied,
    InputBuildFailed,
    ProducerEmittedInvalidEvent,
    RunFinalised,
    TerminationMatched,
)
from tests.support.echoing_model import Echoes
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

RETRY = "transform-may-retry-on-producer-emitted-invalid-event"


class SlowlyEchoes(Echoes):
    async def respond(self, request):
        await asyncio.sleep(0.1)
        return await super().respond(request)


def _pipeline(faults=FAULTS, transformer=None):
    return Pipeline(ROWS, transformer=transformer or Echoes(), faults=faults)


async def _paused(record_root, transformer=None):
    return await _pipeline(transformer=transformer).run(record_root, persistent=True)


async def test_rows_without_a_fault_are_all_transformed(tmp_path):
    result = await _pipeline(Faults()).run(tmp_path)

    assert [row.out for row in recorded(tmp_path, Transformed)] == list(ROWS)
    assert result.status == "finalised"


async def test_an_event_no_producer_declares_is_refused_with_its_reason(tmp_path):
    await _paused(tmp_path)

    refused = recorded(tmp_path, ProducerEmittedInvalidEvent)
    assert [invalid.reason for invalid in refused] == ["unknown_kind"] * 3
    assert "BadEmission" not in {event["kind"] for event in read_record(tmp_path)}


async def test_a_row_refused_once_is_tried_again_with_its_own_text(tmp_path):
    await _paused(tmp_path)

    assert Transformed(row=1, out="beta", attempt=2) in recorded(tmp_path, Transformed)


async def test_a_retry_is_handed_the_reason_of_the_refusal(tmp_path):
    await _paused(tmp_path)

    retries = firings(list(read_record(tmp_path)), RETRY)
    reasons = [retry["payload"]["resolved_input"]["prior_reason"] for retry in retries]
    assert reasons == ["unknown_kind"] * 2
    assert recorded(tmp_path, InjectionApplied)


async def test_a_row_refused_twice_is_escalated(tmp_path):
    await _paused(tmp_path)

    (exhausted,) = recorded(tmp_path, RetryExhausted)
    assert exhausted == RetryExhausted(row=2, reason="unknown_kind", attempts=2)


async def test_a_malformed_row_is_recorded_and_stops_no_other(tmp_path):
    await _paused(tmp_path)

    (failure,) = recorded(tmp_path, InputBuildFailed)
    assert failure.trigger_id == "transform-on-row"
    assert "malformed row 3" in failure.error
    assert [row.row for row in recorded(tmp_path, Transformed)] == [0, 1]


async def test_the_run_pauses_only_when_every_other_row_is_done(tmp_path):
    result = await _paused(tmp_path, SlowlyEchoes())

    assert result.status == "paused"
    assert {row.row for row in recorded(tmp_path, Transformed)} == {0, 1}
    assert recorded(tmp_path, TerminationMatched)[-1].decision == "pause-await-input"
    assert recorded(tmp_path, RunFinalised) == []


async def test_the_operator_recovers_the_row_on_the_same_record(tmp_path):
    paused = await _paused(tmp_path)
    resumed = await _pipeline().resume(tmp_path, Initial(OPERATOR, OVERRIDE))

    assert (resumed.status, resumed.run_id) == ("finalised", paused.run_id)
    assert recorded(tmp_path, Recovered) == [Recovered(row=2, by="operator")]
    positions = [event["seq"] for event in read_record(tmp_path)]
    assert positions == list(range(len(positions)))


class Stray(Struct, frozen=True):
    words: str


async def _stray(_):
    yield Stray(words="no row here")


async def test_a_refused_event_that_names_no_row_is_escalated_and_stops_nothing(tmp_path):
    pipeline, stray = _pipeline(Faults()), Producer(_stray, (Recovered,))
    both = Topology(
        producers=(stray,),
        includes=(pipeline,),
        initial=(Initial(stray, None), *pipeline.initial),
        termination=pipeline.termination,
    )

    result = await both.run(tmp_path, persistent=True)

    (exhausted,) = recorded(tmp_path, RetryExhausted)
    assert exhausted == RetryExhausted(row=None, reason="unknown_kind", attempts=1)
    assert [row.row for row in recorded(tmp_path, Transformed)] == [0, 1, 2, 3]
    assert result.status == "paused"


async def test_a_retry_is_handed_the_text_that_was_refused(tmp_path):
    await _paused(tmp_path)

    retries = firings(list(read_record(tmp_path)), RETRY)
    given = [retry["payload"]["resolved_input"] for retry in retries]
    assert [(retry["row"], retry["refused"]) for retry in given] == [
        (1, "<<invalid>>"),
        (2, "<<persistently-invalid>>"),
    ]


def test_an_override_names_row_one_unless_told_otherwise():
    assert (operator_override().row, operator_override(row=2)) == (1, OVERRIDE)


async def test_row_one_fails_once_and_the_run_is_deterministic_unless_told_otherwise(tmp_path):
    await Pipeline(ROWS, transformer=Echoes()).run(tmp_path)

    attempts = {row.row: row.attempt for row in recorded(tmp_path, Transformed)}
    assert attempts == {0: 1, 1: 2, 2: 1, 3: 1}
    assert_replayable(tmp_path, "3a")
