# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Grader instrument — the cheap-talk loop closes (Grade events on the bus → scored payoff)."""

from enum import StrEnum

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.topology import Fragment
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.topologies._shared.conversation import TRANSCRIPT, conversation_topology, instrument
from substrate.topologies._shared.instruments.grader import Grade, grader_factory, score_grades
from substrate.topologies._shared.instruments.scoring import select_scoring_rule


class _InstName(StrEnum):
    GRADER = "grader"


def _grader_instrument() -> Fragment:
    # the grader composed as an instrument Fragment (the caller-side composition the engine
    # expects): one Producer + a PerEvent Trigger pinned to the Producer's kind + no Route
    # (observation-only).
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
    # a grade per turn after the first (the grader fires on every Turn, skips the empty first)
    assert len(grades) >= 5
    for g in grades:
        assert 0.0 <= g["prior_confidence"] <= 1.0
        assert g["observed_outcome"] in (0.0, 1.0)
    # the durable Grade events convert to a per-claim payoff under a proper rule (Brier here)
    losses = score_grades(grades, select_scoring_rule("brier"))
    # VALUE assertion, not just range (review #22 T5): each claim's Brier loss must equal
    # (confidence - outcome)^2, independently recomputed — catches a scorer that returns a
    # constant (e.g. 0.0), which a range check `0<=v<=1` would let pass.
    expected = {
        g["claim"]: (float(g["prior_confidence"]) - float(g["observed_outcome"])) ** 2
        for g in grades  # last-write per claim, matching score_grades' dict semantics
    }
    assert losses == pytest.approx(expected)
    assert any(v > 0.0 for v in losses.values())  # a real scorer is not all-zero
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_scoring_off_emits_no_grades(tmp_path):
    topo = conversation_topology(
        [DeterministicResponder(seed=0), DeterministicResponder(seed=1)], max_rounds=2
    )
    await Runtime(tmp_path / "run").run(topo)
    assert not [e for e in read_record(tmp_path / "run") if e["kind"] == "Grade"]
