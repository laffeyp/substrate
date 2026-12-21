# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that speakers take turns in order, end in time, and record what their models answer."""

import pytest
from msgspec import Struct

from example_topologies.conversation import Conversation, Converged, Outcome, Speaker, Turn
from example_topologies.prompts import prompt_environment
from substrate import RegistrationError, RunStatus, assert_replayable, first_divergence
from substrate_language_models.deterministic_responder import DeterministicResponder
from tests.support.model_call_stubs import Remembers
from example_topologies.recorded_events import recorded


class Verdict(Struct, frozen=True):
    speaker: int
    word: str


def _read_verdict(text, speaker):
    return Verdict(speaker=speaker, word="end") if text.endswith("end") else None


def _conversation(speakers=2, *, model=None, rounds=3, **options):
    return Conversation(
        [
            Speaker(model or DeterministicResponder(seed=seed), system=f"You are {seed}.")
            for seed in range(speakers)
        ],
        prompts=prompt_environment("example_topologies.conversation"),
        rounds=rounds,
        **options,
    )


def _order(root):
    return [(turn.speaker, turn.round) for turn in recorded(root, Turn)]


async def test_two_speakers_alternate_until_the_rounds_are_spent(tmp_path):
    result = await _conversation(rounds=3).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _order(tmp_path) == [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (2, 3)]


async def test_three_speakers_take_turns_in_order(tmp_path):
    await _conversation(3, rounds=2).run(tmp_path)

    assert _order(tmp_path) == [(1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (3, 2)]


async def test_the_conversation_ends_at_the_turn_in_which_a_speaker_converges(tmp_path):
    result = await _conversation(rounds=5, converge_at=(1, 2)).run(tmp_path)

    assert _order(tmp_path) == [(1, 1), (2, 1)]
    assert recorded(tmp_path, Converged) == [Converged(by=1)]
    assert result.status is RunStatus.FINALISED


def test_one_speaker_is_no_conversation():
    with pytest.raises(RegistrationError, match="at least 2 speakers"):
        _conversation(1)


@pytest.mark.parametrize("rounds", [0, -3])
def test_a_conversation_of_no_rounds_is_refused(rounds):
    with pytest.raises(RegistrationError, match="at least 1 round"):
        _conversation(rounds=rounds)


async def test_a_turn_drops_the_label_a_model_puts_before_its_answer(tmp_path):
    await _conversation(model=Remembers(" S1: S2: I agree."), rounds=1).run(tmp_path)

    assert [turn.text for turn in recorded(tmp_path, Turn)] == ["I agree.", "I agree."]


async def test_an_outcome_is_read_past_the_end_of_the_recorded_turn(tmp_path):
    model = Remembers("x" * 800 + " end")

    await _conversation(model=model, rounds=1, outcome=Outcome(Verdict, _read_verdict)).run(
        tmp_path
    )

    assert {len(turn.text) for turn in recorded(tmp_path, Turn)} == {700}
    assert recorded(tmp_path, Verdict) == [Verdict(1, "end"), Verdict(2, "end")]


async def test_an_answer_without_an_outcome_records_none(tmp_path):
    model = Remembers("I am still thinking.")

    await _conversation(model=model, rounds=1, outcome=Outcome(Verdict, _read_verdict)).run(
        tmp_path
    )

    assert recorded(tmp_path, Verdict) == []


async def test_a_model_is_asked_with_its_system_prompt_and_the_turns_so_far(tmp_path):
    model = Remembers("Tides.")

    await _conversation(model=model, rounds=1).run(tmp_path)

    first, second = model.requests
    assert (first.system, first.prompt) == (
        "You are 0.",
        "You are speaker 1. Open the conversation.",
    )
    assert second.system == "You are 1."
    assert "so far:\n\nS1: Tides.\n\nWrite speaker 2's NEXT turn" in second.prompt


async def test_the_same_stand_ins_hold_the_same_conversation(tmp_path):
    await _conversation(deterministic=True).run(tmp_path / "first")
    await _conversation(deterministic=True).run(tmp_path / "second")

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


@pytest.mark.parametrize("level", ["2", "3a"])
async def test_the_record_of_a_conversation_replays(tmp_path, level):
    await _conversation(deterministic=True).run(tmp_path)

    replayed = assert_replayable(tmp_path, level)

    assert replayed.decisions_verified == 6


async def test_a_conversation_has_three_rounds_and_is_deterministic_unless_told_otherwise(tmp_path):
    conversation = Conversation(
        [Speaker(DeterministicResponder(seed=seed), system="") for seed in range(2)],
        prompts=prompt_environment("example_topologies.conversation"),
    )

    await conversation.run(tmp_path)

    assert _order(tmp_path) == [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (2, 3)]
    assert_replayable(tmp_path, "3a")
