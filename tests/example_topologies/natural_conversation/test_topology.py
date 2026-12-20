# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the instruments change what two speakers say, and are absent when left out."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.conversation.instruments import CommonGround, Grade, Repair
from example_topologies.natural_conversation import NaturalConversation, three_instruments
from example_topologies.natural_conversation.ci_configuration import (
    INSTRUMENT_STAND_IN,
    PROMPTS,
    STAND_INS,
)
from substrate import first_divergence, read_record
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

INSTRUMENTS = three_instruments(INSTRUMENT_STAND_IN, prompts=PROMPTS, deterministic=True)


def _conversation(instruments):
    return NaturalConversation(*STAND_INS, prompts=PROMPTS, rounds=3, instruments=instruments)


@pytest.mark.parametrize("finding", [CommonGround, Repair, Grade])
async def test_an_instrument_answers_every_turn_and_only_when_it_listens(tmp_path, finding):
    await _conversation(INSTRUMENTS).run(tmp_path / "with")
    await _conversation(()).run(tmp_path / "bare")

    assert len(recorded(tmp_path / "with", finding)) == 6
    assert recorded(tmp_path / "bare", finding) == []


async def test_the_next_speaker_is_given_what_the_instruments_found(tmp_path):
    await _conversation(INSTRUMENTS).run(tmp_path)

    later_turns = firings(list(read_record(tmp_path)), "speaker-1-on-turn")
    given = [firing["payload"]["resolved_input"] for firing in later_turns]
    assert len(given) == 2
    assert all(request["common_ground"] and request["repair"] for request in given)


async def test_the_instruments_change_what_is_said_and_not_how_often(tmp_path):
    await _conversation(INSTRUMENTS).run(tmp_path / "with")
    await _conversation(()).run(tmp_path / "bare")

    with_instruments, bare = (recorded(tmp_path / name, Turn) for name in ("with", "bare"))
    assert len(with_instruments) == len(bare) == 6
    assert with_instruments != bare


@pytest.mark.parametrize("instruments", [(), INSTRUMENTS], ids=["bare", "with"])
async def test_the_same_stand_ins_give_the_same_record(tmp_path, instruments):
    for name in ("first", "second"):
        await _conversation(instruments).run(tmp_path / name)

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None
