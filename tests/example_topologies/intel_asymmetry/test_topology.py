# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that both analysts end each turn with a call, and how a call is read from an answer."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.intel_asymmetry import Assessment, IntelAsymmetry, JointCall
from example_topologies.intel_asymmetry.ci_configuration import PROMPTS, STAND_INS
from substrate import first_divergence, read_record
from substrate_language_models.deterministic_responder import DeterministicResponder
from example_topologies.recorded_events import recorded


async def test_each_turn_ends_with_the_call_of_its_analyst(tmp_path):
    await IntelAsymmetry(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    calls = recorded(tmp_path, JointCall)
    assert [call.analyst for call in calls] == [1, 2, 1, 2, 1, 2]
    assert [turn.speaker for turn in recorded(tmp_path, Turn)] == [1, 2, 1, 2, 1, 2]
    makers = [f["producer"]["kind"] for f in read_record(tmp_path) if f["kind"] == "JointCall"]
    assert makers == [f"speaker-{call.analyst}" for call in calls]


@pytest.mark.parametrize(
    ("answer", "assessment", "confidence"),
    [
        ("ASSESSMENT: Routine CONFIDENCE: 75%", Assessment.ROUTINE, 75),
        ("An attack? No. ASSESSMENT: routine", Assessment.ROUTINE, 50),
        ("30% at first, now 80% that they pre-position.", Assessment.OFFENSIVE, 80),
        ("A spring exercise, 65%.", Assessment.ROUTINE, 65),
        ("Call it 40%.", Assessment.UNCERTAIN, 40),
        ("ASSESSMENT: offensive CONFIDENCE: 250%", Assessment.OFFENSIVE, 100),
    ],
)
async def test_a_call_is_read_from_an_answer(tmp_path, answer, assessment, confidence):
    analyst = DeterministicResponder(menu=[answer])

    await IntelAsymmetry(analyst, analyst, prompts=PROMPTS, rounds=1).run(tmp_path)

    assert recorded(tmp_path, JointCall) == [
        JointCall(analyst=1, assessment=assessment, confidence=confidence),
        JointCall(analyst=2, assessment=assessment, confidence=confidence),
    ]


async def test_an_answer_without_a_call_records_none(tmp_path):
    analyst = DeterministicResponder(menu=["What do you see of their materiel?"])

    await IntelAsymmetry(analyst, analyst, prompts=PROMPTS, rounds=1).run(tmp_path)

    assert recorded(tmp_path, JointCall) == []


async def test_the_same_stand_ins_give_the_same_record(tmp_path):
    for name in ("first", "second"):
        await IntelAsymmetry(*STAND_INS, prompts=PROMPTS).run(tmp_path / name)

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None
