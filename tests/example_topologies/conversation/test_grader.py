# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the grader grades every Turn and that its Grades are scored by speaker."""

import pytest

from example_topologies.conversation import Conversation, Speaker, Turn
from example_topologies.conversation.instruments import (
    Grade,
    Grader,
    losses_by_speaker,
    score_grades,
)
from example_topologies.conversation.instruments.scoring import BrierScore
from example_topologies.prompts import prompt_environment
from substrate import RunStatus
from substrate_language_models.deterministic_responder import DeterministicResponder
from example_topologies.recorded_events import recorded

_PROMPTS = prompt_environment("example_topologies.conversation")


def _grader():
    return Grader(DeterministicResponder(seed=999), prompts=_PROMPTS, deterministic=True)


def _conversation(*instruments):
    return Conversation(
        [Speaker(DeterministicResponder(seed=seed), system="") for seed in (0, 1)],
        prompts=_PROMPTS,
        rounds=3,
        instruments=instruments,
    )


async def test_every_turn_is_graded_once_and_the_run_ends(tmp_path):
    result = await _conversation(_grader()).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    graded = [(grade.speaker, grade.round) for grade in recorded(tmp_path, Grade)]
    assert graded == [(turn.speaker, turn.round) for turn in recorded(tmp_path, Turn)]
    assert len(graded) == 6


async def test_a_grade_is_a_confidence_and_an_outcome(tmp_path):
    await _conversation(_grader()).run(tmp_path)

    grades = recorded(tmp_path, Grade)
    assert all(0.0 <= grade.prior_confidence <= 1.0 for grade in grades)
    assert {grade.observed_outcome for grade in grades} <= {0.0, 1.0}


async def test_the_grades_are_scored_by_speaker(tmp_path):
    await _conversation(_grader()).run(tmp_path)
    grades = recorded(tmp_path, Grade)

    losses = losses_by_speaker(grades, BrierScore())

    assert losses.keys() == {1, 2}
    assert losses[1] == pytest.approx(
        [(g.prior_confidence - g.observed_outcome) ** 2 for g in grades if g.speaker == 1]
    )
    assert all(loss > 0.0 for loss in losses[1])


async def test_each_claim_has_a_loss_under_the_rule_a_caller_brings(tmp_path):
    class Miss:
        name = "miss"

        def score(self, prediction, outcome):
            return abs(prediction.confidence - outcome.value)

    await _conversation(_grader()).run(tmp_path)
    grades = recorded(tmp_path, Grade)

    assert score_grades(grades, Miss()) == {
        f"S{grade.speaker}-r{grade.round}": abs(grade.prior_confidence - grade.observed_outcome)
        for grade in grades
    }


async def test_a_conversation_without_the_grader_records_no_grade(tmp_path):
    await _conversation().run(tmp_path)

    assert recorded(tmp_path, Grade) == []
