# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each Decision of a TerminationPolicy is carried out on the Bus and recorded."""

import pytest

from substrate.bus.open_bus import OpenBus
from substrate.bus.phase import RunPhase
from substrate.event import Event
from substrate.event.kinds import RUN_FINALISED, TERMINATION_MATCHED
from substrate.record.record_reader import read_record
from substrate.record.record_writer import RecordWriter
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.termination.terminator import Terminator

_EVENT = Event(seq=0, kind="Draft", schema="Draft@1", producer=None, t=0.0, payload={})


@pytest.fixture
def record(tmp_path):
    writer = RecordWriter(tmp_path)
    yield writer
    writer.close()


def _deciding(decision, **declared):
    return TerminationPolicy("the-policy", lambda context: decision, **declared)


def _consulted(record, policy):
    cancelled = []
    bus = OpenBus(record, producers=(), admission=1)
    terminator = Terminator(policy, bus, record, lambda *asked: cancelled.append(asked))
    terminator.consult(_EVENT)
    return bus, terminator, cancelled


def _recorded(tmp_path):
    return [(frame["kind"], frame["payload"]) for frame in read_record(tmp_path)]


def test_a_run_that_continues_records_nothing(record, tmp_path):
    bus, _, _ = _consulted(record, _deciding(Decision.CONTINUE))

    assert bus.phase is RunPhase.RUNNING
    assert _recorded(tmp_path) == []


def test_a_finalised_run_records_the_policy_and_its_payload(record, tmp_path):
    policy = _deciding(Decision.FINALISE_RUN, finalisation=lambda context: {"answer": 42})

    bus, terminator, _ = _consulted(record, policy)

    assert bus.phase is RunPhase.FINALISED
    assert terminator.finalisation_payload == {"answer": 42}
    assert _recorded(tmp_path) == [
        (TERMINATION_MATCHED, {"policy": "the-policy", "decision": "finalise-run"}),
        (RUN_FINALISED, {"finalisation_payload": {"answer": 42}}),
    ]


def _raise(_context):
    raise LookupError("no answer")


@pytest.mark.parametrize(
    ("finalisation", "reason"),
    [
        (_raise, "finalisation callback raised: LookupError: no answer"),
        (lambda context: float("nan"), "finalisation payload not canonical"),
    ],
)
def test_a_payload_that_cannot_be_recorded_is_dropped_with_its_reason(
    record, tmp_path, finalisation, reason
):
    policy = _deciding(Decision.FINALISE_RUN, finalisation=finalisation)

    bus, terminator, _ = _consulted(record, policy)

    assert bus.phase is RunPhase.FINALISED
    assert terminator.finalisation_payload is None
    assert _recorded(tmp_path)[-1][1]["finalisation_payload_dropped"].startswith(reason)


def test_a_paused_run_records_what_it_waits_for(record, tmp_path):
    policy = _deciding(Decision.PAUSE_AWAIT_INPUT, resume_condition="Approval")

    bus, _, _ = _consulted(record, policy)

    assert bus.phase is RunPhase.PAUSED
    assert _recorded(tmp_path)[-1][1]["resume_condition"] == "Approval"


def test_the_others_are_cancelled_for_the_event_that_asked(record):
    _, _, cancelled = _consulted(record, _deciding(Decision.CANCEL_OTHERS))

    assert cancelled == [(_EVENT, "the-policy")]


def test_a_run_that_cannot_end_fails_and_names_its_policy(record, tmp_path):
    bus, terminator, _ = _consulted(record, _deciding(Decision.CONTINUE))

    terminator.fail_stuck_quiescent()

    assert bus.phase is RunPhase.FAILED
    ((kind, payload),) = _recorded(tmp_path)
    assert kind == RUN_FINALISED
    assert (payload["reason"], payload["policy"]) == ("stuck_quiescent", "the-policy")
