# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Grader instrument — the cheap-talk loop closes (Grade events on the bus → scored payoff)."""

from enum import StrEnum

import pytest

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topology.definition import Fragment
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.examples.conversation.engine import TRANSCRIPT, conversation_topology, instrument
from substrate.examples.conversation.instruments.grader import Grade, grader_factory, score_grades
from substrate.examples.conversation.instruments.scoring import select_scoring_rule


class _InstName(StrEnum):
    GRADER = "grader"


def _grader_instrument() -> Fragment:
    return instrument(
        _InstName.GRADER,
        emits=(Grade,),
        factory=grader_factory(DeterministicResponder(seed=999)),
        input=lambda c: {"round": c.event.round, "prior_turns": list(c[TRANSCRIPT])},
        deterministic=True,
    )


@pytest.mark.timeout(15)
async def test_grader_emits_grades_and_they_score(tmp_path):
    topo = conversation_topology(
        [DeterministicResponder(seed=0), DeterministicResponder(seed=1)],
        max_rounds=3,
        instruments=[_grader_instrument()],
    )
    await Runtime(tmp_path / "run").run(topo)
    envs = list(read_record(tmp_path / "run"))
    grades = [e["payload"] for e in envs if e["kind"] == "Grade"]
    assert len(grades) >= 5
    for g in grades:
        assert 0.0 <= g["prior_confidence"] <= 1.0
        assert g["observed_outcome"] in (0.0, 1.0)
    losses = score_grades(grades, select_scoring_rule("brier"))
    expected = {
        g["claim"]: (float(g["prior_confidence"]) - float(g["observed_outcome"])) ** 2
        for g in grades
    }
    assert losses == pytest.approx(expected)
    assert any(v > 0.0 for v in losses.values())
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_scoring_off_emits_no_grades(tmp_path):
    topo = conversation_topology(
        [DeterministicResponder(seed=0), DeterministicResponder(seed=1)], max_rounds=2
    )
    await Runtime(tmp_path / "run").run(topo)
    assert not [e for e in read_record(tmp_path / "run") if e["kind"] == "Grade"]
