# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the instruments record after a Turn, and that the next speaker is given it."""

import pytest

from examples.conversation import Conversation, Speaker
from examples.conversation.instruments import (
    CommonGround,
    CommonGroundKeeper,
    Grader,
    Repair,
    RepairDetector,
)
from examples.prompts import prompt_environment
from substrate import read_record
from tests.support.model_call_stubs import Remembers
from tests.support.recorded_events import recorded
from tests.support.trigger_firings import firings


def _conversation(first, second, *instruments, rounds=2):
    return Conversation(
        [Speaker(first, system=""), Speaker(second, system="")],
        prompts=prompt_environment("examples.conversation"),
        rounds=rounds,
        instruments=instruments,
    )


@pytest.mark.parametrize("instrument", [CommonGroundKeeper, RepairDetector, Grader])
def test_the_trigger_of_an_instrument_is_named_after_its_producer(instrument):
    (trigger,) = instrument().triggers

    assert trigger.id == f"{trigger.start.kind}-on-turn"


async def test_the_common_ground_is_the_last_three_turns(tmp_path):
    await _conversation(Remembers("tides"), Remembers("moon"), CommonGroundKeeper()).run(tmp_path)

    assert [ground.facts for ground in recorded(tmp_path, CommonGround)] == [
        ("S1: tides",),
        ("S1: tides", "S2: moon"),
        ("S1: tides", "S2: moon", "S1: tides"),
        ("S2: moon", "S1: tides", "S2: moon"),
    ]


async def test_a_fact_keeps_the_first_forty_characters_of_a_turn(tmp_path):
    long, short = Remembers("a" * 40 + "b"), Remembers("moon")

    await _conversation(long, short, CommonGroundKeeper(), rounds=1).run(tmp_path)

    assert recorded(tmp_path, CommonGround)[0].facts == ("S1: " + "a" * 40,)


async def test_repair_is_called_for_in_the_even_rounds(tmp_path):
    await _conversation(Remembers("tides"), Remembers("moon"), RepairDetector()).run(tmp_path)

    repairs = recorded(tmp_path, Repair)
    assert [(repair.round, str(repair.status)) for repair in repairs] == [
        (1, "ok"),
        (1, "ok"),
        (2, "misaligned"),
        (2, "misaligned"),
    ]


async def test_a_speaker_is_given_what_was_found_before_the_turn_it_answers(tmp_path):
    instruments = (CommonGroundKeeper(), RepairDetector())

    await _conversation(Remembers("tides"), Remembers("moon"), *instruments).run(tmp_path)

    (second_of_round_two,) = firings(list(read_record(tmp_path)), "speaker-2-on-turn")[1:]
    given = second_of_round_two["payload"]["resolved_input"]
    assert given["common_ground"]["facts"] == ["S1: tides", "S2: moon"]
    assert given["repair"]["status"] == "ok"


async def test_the_prompt_holds_the_common_ground_and_the_call_for_repair(tmp_path):
    first, second = Remembers("tides"), Remembers("moon")
    instruments = (CommonGroundKeeper(), RepairDetector())

    await _conversation(first, second, *instruments, rounds=3).run(tmp_path)

    assert "REQUIRES REPAIR" not in second.requests[1].prompt
    assert first.requests[2].prompt.endswith(
        "\nCOMMON GROUND SO FAR: ['S1: tides', 'S2: moon', 'S1: tides']"
        "\nREQUIRES REPAIR: deterministic misalignment cue (round parity)"
    )
