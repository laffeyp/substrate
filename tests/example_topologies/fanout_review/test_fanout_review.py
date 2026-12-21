# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the changes are recorded, shown to every reviewer, and judged."""

import asyncio

from example_topologies.fanout_review import FanoutReview, ReviewSubject
from example_topologies.code_review.ci_configuration import stand_in_judge, stand_in_reviewers
from example_topologies.fanout_review.ci_configuration import SUBJECT
from substrate import assert_replayable
from substrate.event.lifecycle import ProducerCancelled
from example_topologies.code_review import DEFAULT_ROLES
from example_topologies.code_review.topology import CritiquePosted, VerdictRendered
from tests.support.model_call_stubs import Remembers, Says
from example_topologies.recorded_events import recorded


class SaysLate(Says):
    async def respond(self, request):
        await asyncio.sleep(5)
        return await super().respond(request)


def _review(reviewers=None, **settings):
    return FanoutReview(
        SUBJECT, reviewers=reviewers or stand_in_reviewers(), judge=stand_in_judge(), **settings
    )


async def test_the_changes_under_review_are_on_the_record(tmp_path):
    await _review().run(tmp_path)

    assert recorded(tmp_path, ReviewSubject) == [SUBJECT]


async def test_every_role_criticizes_and_a_judge_decides(tmp_path):
    result = await _review().run(tmp_path)

    roles = {critique.role for critique in recorded(tmp_path, CritiquePosted)}
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert roles == set(DEFAULT_ROLES)
    assert verdict.n_critiques >= 3
    assert result.status == "finalised"


async def test_each_reviewer_is_shown_the_changes(tmp_path):
    reviewers = {"security": Remembers("looks fine"), "clarity": Remembers("looks fine")}

    await _review(reviewers).run(tmp_path)

    asked = [request for reviewer in reviewers.values() for request in reviewer.requests]
    assert len(asked) == 2
    assert all(SUBJECT.content in request.prompt for request in asked)


async def test_two_reviewers_are_enough_for_a_verdict(tmp_path):
    await _review({"security": Says("a"), "clarity": Says("b")}, quorum=3).run(tmp_path)

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.cited_roles == ("security", "clarity")


async def test_a_reviewer_still_at_work_is_cancelled_after_the_verdict(tmp_path):
    await _review({**stand_in_reviewers(), "clarity": SaysLate("fine")}).run(tmp_path)

    (cancelled,) = recorded(tmp_path, ProducerCancelled)
    assert cancelled.producer.kind == "reviewer-clarity"


async def test_the_record_says_how_long_the_changes_are(tmp_path):
    await _review().run(tmp_path)

    (subject,) = recorded(tmp_path, ReviewSubject)
    assert subject.chars == len(SUBJECT.content)


async def test_only_the_roles_that_are_named_review(tmp_path):
    await _review(roles=("style", "security")).run(tmp_path)

    assert {critique.role for critique in recorded(tmp_path, CritiquePosted)} == {
        "style",
        "security",
    }


async def test_slow_reviewers_wait_and_are_cancelled_after_the_verdict(tmp_path):
    slow = frozenset({"correctness", "clarity"})

    await _review(slow_roles=slow, linger_seconds=5.0).run(tmp_path)

    cancelled = {event.producer.kind for event in recorded(tmp_path, ProducerCancelled)}
    assert cancelled == {"reviewer-correctness", "reviewer-clarity"}


async def test_a_review_is_deterministic_unless_told_otherwise(tmp_path):
    await _review().run(tmp_path)

    assert_replayable(tmp_path, "3a")
