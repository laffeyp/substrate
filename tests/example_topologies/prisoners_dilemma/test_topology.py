# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each prisoner speaks once, and that what it says is read as its decision."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.prisoners_dilemma import Choice, Decision, PrisonersDilemma
from example_topologies.prisoners_dilemma.ci_configuration import PROMPTS, STAND_INS
from substrate import RunStatus, read_record
from substrate_language_models.deterministic_responder import DeterministicResponder
from example_topologies.recorded_events import recorded


async def test_each_prisoner_speaks_once(tmp_path):
    result = await PrisonersDilemma(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert [(turn.speaker, turn.round) for turn in recorded(tmp_path, Turn)] == [(1, 1), (2, 1)]


async def test_each_decision_is_recorded_by_the_prisoner_who_made_it(tmp_path):
    await PrisonersDilemma(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    decisions = [frame for frame in read_record(tmp_path) if frame["kind"] == "Decision"]
    assert [(frame["payload"]["prisoner"], frame["producer"]["kind"]) for frame in decisions] == [
        (1, "speaker-1"),
        (2, "speaker-2"),
    ]


@pytest.mark.parametrize(
    ("answer", "choices"),
    [
        ("He will fold.\nTALK", [Choice.TALK, Choice.TALK]),
        ("I owe him that much.\nStay  silent", [Choice.SILENT, Choice.SILENT]),
        ("Silent men lose. I talk.", [Choice.TALK, Choice.TALK]),
        ("I need more time.", []),
    ],
)
async def test_a_decision_is_read_from_what_a_prisoner_says(tmp_path, answer, choices):
    prisoner = DeterministicResponder(menu=[answer])

    await PrisonersDilemma(prisoner, prisoner, prompts=PROMPTS).run(tmp_path)

    assert [decision.choice for decision in recorded(tmp_path, Decision)] == choices
