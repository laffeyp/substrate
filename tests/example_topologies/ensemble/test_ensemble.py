# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests when the ensemble's adjudicator starts, what it picks, and whom its end cancels."""

import pytest

from example_topologies.ensemble import Candidate, Ensemble, Verdict
from example_topologies.ensemble.ci_configuration import (
    QUESTION,
    stand_in_adjudicator,
    stand_in_members,
)
from example_topologies.prompts import prompt_environment
from substrate import assert_replayable, read_record
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import (
    ProducerCancelled,
    ProducerCompleted,
    RunStarted,
    TerminationMatched,
)
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings


def _ensemble(**settings):
    return Ensemble(
        QUESTION,
        members=stand_in_members(),
        adjudicator=stand_in_adjudicator(),
        prompts=prompt_environment("example_topologies.ensemble"),
        deterministic=True,
        **settings,
    )


def _producers(root, event_type):
    return sorted(event.producer.kind for event in recorded(root, event_type))


async def test_the_adjudicator_starts_once_when_a_quorum_has_answered(tmp_path):
    await _ensemble(quorum=3).run(tmp_path)

    events = list(read_record(tmp_path))
    (fired,) = firings(events, "adjudicate-ready-on-candidate")
    answered = [e for e in events if e["kind"] == "Candidate" and e["seq"] < fired["seq"]]
    assert len(answered) >= 3


async def test_the_verdict_is_the_answer_of_one_member(tmp_path):
    result = await _ensemble().run(tmp_path)

    (verdict,) = recorded(tmp_path, Verdict)
    assert Candidate(verdict.chosen, verdict.answer) in recorded(tmp_path, Candidate)
    assert result.status == "finalised"
    assert list(read_record(tmp_path))[-1]["kind"] == RUN_FINALISED


async def test_the_members_still_at_work_are_cancelled_after_the_verdict(tmp_path):
    result = await _ensemble(slow_members=frozenset({"m3", "m4"}), linger_seconds=5.0).run(tmp_path)

    assert _producers(tmp_path, ProducerCancelled) == ["answer-m3", "answer-m4"]
    assert _producers(tmp_path, ProducerCompleted).count("adjudicate") == 1
    assert len(recorded(tmp_path, Verdict)) == 1
    matched = recorded(tmp_path, TerminationMatched)
    assert "cancel-others" in {termination.decision for termination in matched}
    assert result.status == "finalised"


async def test_the_record_replays_its_decisions(tmp_path):
    await _ensemble().run(tmp_path)

    assert recorded(tmp_path, RunStarted)[0].config["replay_ceiling"] == "3a"
    assert assert_replayable(tmp_path, "2").decisions_verified > 0


def test_a_quorum_of_more_than_the_members_is_refused():
    with pytest.raises(ValueError, match="quorum must be <= 5 members, got 6"):
        _ensemble(quorum=6)


async def test_an_ensemble_is_deterministic_unless_told_otherwise(tmp_path):
    ensemble = Ensemble(
        QUESTION,
        members=stand_in_members(),
        adjudicator=stand_in_adjudicator(),
        prompts=prompt_environment("example_topologies.ensemble"),
    )

    await ensemble.run(tmp_path)

    assert_replayable(tmp_path, "3a")
