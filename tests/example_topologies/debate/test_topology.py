# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the two sides of a debate alternate, each with its own brief on the topic."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.debate import Debate
from example_topologies.debate.ci_configuration import PROMPTS, STAND_INS
from substrate import RunStatus
from example_topologies.recorded_events import recorded


async def test_the_sides_alternate_for_three_rounds(tmp_path):
    result = await Debate(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    turns = [(turn.speaker, turn.round) for turn in recorded(tmp_path, Turn)]
    assert turns == [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (2, 3)]


@pytest.mark.parametrize(
    ("side", "opening"),
    [
        ("pro", 'You argue PRO: "Tea is best."\n'),
        ("con", 'You argue CON: "Tea is best." is false.\n'),
    ],
)
def test_each_side_is_briefed_on_the_topic_and_the_rules(side, opening):
    brief = PROMPTS.get_template(f"{side}.j2").render(topic="Tea is best.")

    assert brief.startswith(opening)
    assert brief.endswith("Keep each turn under ~90 words.")
    assert "\nVOICE: first person" in brief


async def test_another_topic_makes_another_debate(tmp_path):
    await Debate(*STAND_INS, prompts=PROMPTS, rounds=1).run(tmp_path / "default")
    await Debate(*STAND_INS, prompts=PROMPTS, topic="Tea is best.", rounds=1).run(tmp_path / "tea")

    assert recorded(tmp_path / "default", Turn) != recorded(tmp_path / "tea", Turn)
