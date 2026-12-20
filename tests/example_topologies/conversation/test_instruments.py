# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the instruments record after a Turn, and that the next speaker is given it."""

from enum import StrEnum

import pytest
from msgspec import Struct

from example_topologies.conversation import Conversation, Speaker, Turn
from example_topologies.conversation.instruments import (
    CommonGround,
    CommonGroundKeeper,
    Grader,
    Instrument,
    Repair,
    RepairDetector,
    RepairStatus,
    always,
    misaligned_in_even_rounds,
)
from example_topologies.prompts import prompt_environment
from substrate import read_record
from substrate_language_models.deterministic_responder import DeterministicResponder
from tests.support.model_call_stubs import Remembers
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

_PROMPTS = prompt_environment("example_topologies.conversation")
_STAND_IN = DeterministicResponder(seed=999)


def _keeper(responder=_STAND_IN):
    return CommonGroundKeeper(responder, prompts=_PROMPTS)


def _detector(responder=_STAND_IN, status_in=misaligned_in_even_rounds):
    return RepairDetector(responder, prompts=_PROMPTS, status_in=status_in)


def _conversation(first, second, *instruments, rounds=2):
    return Conversation(
        [Speaker(first, system=""), Speaker(second, system="")],
        prompts=_PROMPTS,
        rounds=rounds,
        instruments=instruments,
    )


@pytest.mark.parametrize("instrument", [CommonGroundKeeper, RepairDetector, Grader])
def test_the_trigger_of_an_instrument_is_named_after_its_producer(instrument):
    (trigger,) = instrument(_STAND_IN, prompts=_PROMPTS).triggers

    assert trigger.id == trigger.start.kind


async def test_the_common_ground_is_the_last_three_turns(tmp_path):
    await _conversation(Remembers("tides"), Remembers("moon"), _keeper()).run(tmp_path)

    assert [ground.facts for ground in recorded(tmp_path, CommonGround)] == [
        ("S1: tides",),
        ("S1: tides", "S2: moon"),
        ("S1: tides", "S2: moon", "S1: tides"),
        ("S2: moon", "S1: tides", "S2: moon"),
    ]


async def test_a_fact_keeps_the_first_forty_characters_of_a_turn(tmp_path):
    long, short = Remembers("a" * 40 + "b"), Remembers("moon")

    await _conversation(long, short, _keeper(), rounds=1).run(tmp_path)

    assert recorded(tmp_path, CommonGround)[0].facts == ("S1: " + "a" * 40,)


async def test_repair_is_called_for_in_the_even_rounds(tmp_path):
    await _conversation(Remembers("tides"), Remembers("moon"), _detector()).run(tmp_path)

    repairs = recorded(tmp_path, Repair)
    assert [(repair.round, str(repair.status)) for repair in repairs] == [
        (1, "ok"),
        (1, "ok"),
        (2, "misaligned"),
        (2, "misaligned"),
    ]


async def test_a_speaker_is_given_what_was_found_before_the_turn_it_answers(tmp_path):
    instruments = (_keeper(), _detector())

    await _conversation(Remembers("tides"), Remembers("moon"), *instruments).run(tmp_path)

    (second_of_round_two,) = firings(list(read_record(tmp_path)), "speaker-2-on-turn")[1:]
    given = second_of_round_two["payload"]["resolved_input"]
    assert given["common_ground"]["facts"] == ["S1: tides", "S2: moon"]
    assert given["repair"]["status"] == "ok"


async def test_the_prompt_holds_the_common_ground_and_the_call_for_repair(tmp_path):
    first, second = Remembers("tides"), Remembers("moon")
    instruments = (_keeper(), _detector())

    await _conversation(first, second, *instruments, rounds=3).run(tmp_path)

    assert "REQUIRES REPAIR" not in second.requests[1].prompt
    assert first.requests[2].prompt.endswith(
        "\nCOMMON GROUND SO FAR: ['S1: tides', 'S2: moon', 'S1: tides']"
        "\nREQUIRES REPAIR: deterministic misalignment cue (round parity)"
    )


@pytest.mark.parametrize(
    ("instrument", "asked"),
    [
        (CommonGroundKeeper, "update common ground from 1 turns"),
        (RepairDetector, "scan the latest turn for misalignment"),
        (Grader, "grade the prior speaker's confidence claims"),
    ],
)
async def test_an_instrument_asks_its_model_after_every_turn(tmp_path, instrument, asked):
    model = Remembers("noted")

    await _conversation(
        Remembers("tides"), Remembers("moon"), instrument(model, prompts=_PROMPTS)
    ).run(tmp_path)

    assert len(model.requests) == 4
    assert model.requests[0].prompt == asked


@pytest.mark.parametrize("status", list(RepairStatus))
async def test_a_detector_may_hold_one_status_for_every_round(tmp_path, status):
    detector = _detector(status_in=always(status))

    await _conversation(Remembers("tides"), Remembers("moon"), detector).run(tmp_path)

    assert [repair.status for repair in recorded(tmp_path, Repair)] == [status] * 4


async def test_a_detector_finds_no_fault_unless_it_is_told_to(tmp_path):
    detector = RepairDetector(_STAND_IN, prompts=_PROMPTS)

    await _conversation(Remembers("tides"), Remembers("moon"), detector).run(tmp_path)

    assert {repair.status for repair in recorded(tmp_path, Repair)} == {RepairStatus.OK}


async def test_an_instrument_of_a_callers_own_listens_to_every_turn(tmp_path):
    class Length(Struct, frozen=True):
        characters: int

    class Name(StrEnum):
        MEASURE = "measure"

    async def measure(turn):
        yield Length(characters=len(turn.text))

    ruler = Instrument(Name.MEASURE, measure, emits=(Length,), input=lambda context: context.event)

    await _conversation(Remembers("tides"), Remembers("moon!!"), ruler, rounds=1).run(tmp_path)

    assert len(recorded(tmp_path, Turn)) == 2
    assert recorded(tmp_path, Length) == [Length(5), Length(6)]
