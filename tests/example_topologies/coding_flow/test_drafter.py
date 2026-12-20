# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the candidate a coding flow records when the call of its model succeeds or fails."""

from msgspec import convert

from example_topologies.best_of_n import Candidate
from example_topologies.coding_flow import CodingFlow, CodingTask
from substrate import Initial, Topology, quiescence, read_record
from substrate.event.kinds import PRODUCER_COMPLETED, PRODUCER_EMITTED_INVALID
from substrate_language_models.model_call import ModelUsage
from tests.support.model_call_stubs import USAGE, Raises, Says
from example_topologies.recorded_events import recorded

_TASK = CodingTask(name="any", spec="Write it.", gate="false", fixtures={}, ci_good="", ci_bad="")


class RaisesFromAnother:
    async def respond(self, request):
        try:
            raise OSError("disk")
        except OSError as cause:
            raise RuntimeError("wrapped") from cause


async def _drafted(root, *responders, n=1):
    await CodingFlow(_TASK, responders=responders, n=n, max_rounds=1).run(root)
    return sorted(recorded(root, Candidate), key=lambda candidate: candidate.slot)


async def _emitted(root, responders, *, round_number=1, slot=0):
    flow = CodingFlow(_TASK, responders=responders, n=1, max_rounds=1)
    drafter = next(producer for producer in flow.producers if producer.kind == "drafter")
    asked = {"round": round_number, "slot": slot, "context": ""}
    await Topology(
        producers=(drafter,),
        initial=(Initial(drafter, asked),),
        termination=quiescence(),
    ).run(root)
    events = list(read_record(root, resolve_blobs=True))
    assert sum(event["kind"] == PRODUCER_COMPLETED for event in events) == 1
    assert not any(event["kind"] == PRODUCER_EMITTED_INVALID for event in events)
    types = {ModelUsage.__name__: ModelUsage, Candidate.__name__: Candidate}
    return [
        convert(event["payload"], types[event["kind"]])
        for event in events
        if not event["kind"].startswith("substrate.")
    ]


async def test_a_reply_is_recorded_with_its_usage(tmp_path):
    events = await _emitted(tmp_path, [Says("files")])

    assert events == [USAGE, Candidate(round=1, slot=0, response="files")]


async def test_a_failed_call_is_recorded_as_a_candidate_that_names_the_error(tmp_path):
    events = await _emitted(tmp_path, [Raises()], round_number=2)

    assert events == [
        Candidate(round=2, slot=0, response="[model call failed: RuntimeError: model unreachable]")
    ]
    assert not any(isinstance(event, ModelUsage) for event in events)


async def test_a_failed_call_names_the_cause_of_its_error(tmp_path):
    events = await _emitted(tmp_path, [RaisesFromAnother()])

    assert events == [
        Candidate(
            round=1,
            slot=0,
            response="[model call failed: RuntimeError: wrapped; caused by OSError: disk]",
        )
    ]


async def test_a_wrapped_slot_selects_the_failing_model(tmp_path):
    events = await _emitted(tmp_path, [Says("fine"), Raises()], slot=3)

    assert [type(event) for event in events] == [Candidate]
    assert events[0].response.startswith("[model call failed: RuntimeError")


async def test_the_models_take_the_drafts_in_turn(tmp_path):
    drafted = await _drafted(tmp_path, Says("first"), Says("second"), n=3)

    assert [candidate.response for candidate in drafted] == ["first", "second", "first"]
