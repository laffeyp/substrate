# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the code review: its quorum, its verdict, and what becomes of slow and failed reviewers."""

import pytest

from example_topologies.code_review import (
    DEFAULT_ROLES,
    CodeReview,
    CritiquePosted,
    VerdictRendered,
)
from example_topologies.code_review.ci_configuration import (
    CODE,
    stand_in_judge,
    stand_in_reviewers,
)
from substrate import RunStatus, assert_replayable, first_divergence, read_record
from substrate.event.lifecycle import ProducerCancelled, ProducerFailed, TerminationMatched
from substrate_language_models.model_call import ModelUsage
from tests.support.model_call_stubs import Raises, Remembers, Says
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings


def _review(*, failing=(), judge=None, **settings):
    reviewers = stand_in_reviewers() | {role: Raises() for role in failing}
    return CodeReview(CODE, responders=reviewers, judge=judge or stand_in_judge(), **settings)


def _failed_reviewers(root):
    return sorted(failed.producer.kind for failed in recorded(root, ProducerFailed))


@pytest.mark.timeout(15)
async def test_the_judge_starts_once_with_the_critiques_there_are(tmp_path):
    result = await _review(quorum=3).run(tmp_path)

    (firing,) = firings(list(read_record(tmp_path)), "adjudicate")
    before = [
        frame["payload"]
        for frame in read_record(tmp_path)
        if frame["kind"] == "CritiquePosted" and frame["seq"] < firing["seq"]
    ]
    assert firing["payload"]["resolved_input"] == {"critiques": before}
    assert len(before) >= 3
    assert result.status is RunStatus.FINALISED
    assert len(recorded(tmp_path, VerdictRendered)) == 1
    assert list(read_record(tmp_path))[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_the_verdict_cites_the_roles_it_rests_on(tmp_path):
    result = await _review().run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert result.status is RunStatus.FINALISED
    assert set(verdict.cited_roles) <= set(DEFAULT_ROLES)
    assert len(verdict.cited_roles) == verdict.n_critiques >= 3
    assert verdict.decision in {"approve", "request-changes", "block"}


@pytest.mark.parametrize("quorum", [1, 5])
async def test_the_verdict_rests_on_at_least_a_quorum_of_critiques(tmp_path, quorum):
    result = await _review(quorum=quorum).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.n_critiques >= quorum


async def test_each_reviewer_is_asked_for_its_own_role(tmp_path):
    reviewers = {role: Remembers("looks fine") for role in ("security", "style")}

    await CodeReview(
        CODE, responders=reviewers, judge=Says("approve"), roles=("security", "style"), quorum=2
    ).run(tmp_path)

    asked = {role: reviewer.requests[0].prompt for role, reviewer in reviewers.items()}
    assert asked["style"] == (
        "You are the STYLE reviewer. Review this code for style problems ONLY and name the single "
        f"most important style issue in one sentence; ignore issues outside style.\n{CODE}"
    )
    assert asked["security"] == asked["style"].replace("STYLE", "SECURITY").replace(
        "style", "security"
    )


@pytest.mark.timeout(15)
@pytest.mark.parametrize(
    ("reply", "decision"),
    [
        ("The injection is the most serious. Verdict: block", "block"),
        ("Nothing here would block a merge; approve", "approve"),
        ("Style nits only, but not approve as is: request-changes", "request-changes"),
    ],
)
async def test_the_judge_decides_by_the_last_verdict_word_of_its_reply(tmp_path, reply, decision):
    await _review(judge=Says(reply)).run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.decision == decision


@pytest.mark.parametrize(
    ("summary", "decision"), [("e", "request-changes"), ("d", "approve"), ("c", "block")]
)
async def test_a_judge_without_a_verdict_word_decides_by_the_severity(tmp_path, summary, decision):
    reviewers = {"style": Says(summary)}

    await CodeReview(
        CODE, responders=reviewers, judge=Says("hard to say"), roles=("style",), quorum=1
    ).run(tmp_path)

    (critique,) = recorded(tmp_path, CritiquePosted)
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert critique.severity == ord(summary) % 5 + 1
    assert verdict.decision == decision


async def test_a_review_without_a_judge_decides_by_the_severity(tmp_path):
    await CodeReview(
        CODE, responders={"style": Says("c")}, judge=None, roles=("style",), quorum=1
    ).run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.decision == "block"
    assert len(recorded(tmp_path, ModelUsage)) == 1


@pytest.mark.timeout(15)
async def test_the_reviewers_still_at_work_are_cancelled_after_the_verdict(tmp_path):
    slow = frozenset({"correctness", "clarity"})

    result = await _review(slow_roles=slow, linger_seconds=5.0).run(tmp_path)

    cancelled = sorted(event.producer.kind for event in recorded(tmp_path, ProducerCancelled))
    decisions = [matched.decision for matched in recorded(tmp_path, TerminationMatched)]
    assert result.status is RunStatus.FINALISED
    assert cancelled == ["reviewer-clarity", "reviewer-correctness"]
    assert "cancel-others" in decisions
    assert list(read_record(tmp_path))[-1]["kind"] == "substrate.RunFinalised"


async def test_a_review_that_misses_its_quorum_ends_without_a_verdict(tmp_path):
    failing = [role for role in DEFAULT_ROLES if role != "security"]

    result = await _review(failing=failing).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _failed_reviewers(tmp_path) == sorted(f"reviewer-{role}" for role in failing)
    assert recorded(tmp_path, VerdictRendered) == []


async def test_one_failed_reviewer_does_not_stop_the_verdict(tmp_path):
    result = await _review(failing=["security"]).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _failed_reviewers(tmp_path) == ["reviewer-security"]
    assert len(recorded(tmp_path, VerdictRendered)) == 1


async def test_two_reviews_write_the_same_events(tmp_path):
    await _review().run(tmp_path / "first")
    await _review().run(tmp_path / "second")

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


async def test_the_decisions_of_a_review_replay(tmp_path):
    await _review().run(tmp_path)

    assert read_record(tmp_path).__next__()["payload"]["config"]["replay_ceiling"] == "3a"
    assert assert_replayable(tmp_path, "2").decisions_verified > 0
