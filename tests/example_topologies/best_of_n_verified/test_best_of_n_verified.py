# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that drafts are verified, corrected with the feedback, and end solved or exhausted."""

import pytest

from example_topologies.best_of_n_verified import BestOfNVerified, verify_by_check, verify_by_model
from example_topologies.prompts import prompt_environment
from substrate.event.lifecycle import ProducerCompleted
from substrate_language_models.model_call import ModelUsage
from example_topologies.best_of_n import Candidate, Exhausted, Solved, Verdict
from tests.support.echoing_model import Echoes
from tests.support.model_call_stubs import Raises, Says
from example_topologies.recorded_events import recorded

PROMPTS = prompt_environment("example_topologies.best_of_n_verified")
TASK = "name a prime number"


def _accept(response):
    return True, "accepted"


def _reject(response):
    return False, "not a prime"


def _best(drafter, check, **numbers):
    return BestOfNVerified(
        TASK, drafter=drafter, verify=verify_by_check(check), prompts=PROMPTS, **numbers
    )


async def test_a_candidate_that_passes_solves_the_task(tmp_path):
    result = await _best(Says("7"), _accept, n=3).run(tmp_path)

    assert [verdict.passed for verdict in recorded(tmp_path, Verdict)] == [True] * 3
    assert len(recorded(tmp_path, Solved)) == 1
    assert recorded(tmp_path, Exhausted) == []
    assert result.status == "finalised"


async def test_the_included_loop_runs_each_of_its_producers(tmp_path):
    await _best(Says("7"), _accept, n=1).run(tmp_path)

    ended = {completed.producer.kind for completed in recorded(tmp_path, ProducerCompleted)}
    assert {"seeder", "drafter", "validator"} <= ended


async def test_rejected_candidates_are_drafted_again_until_the_rounds_end(tmp_path):
    result = await _best(Says("8"), _reject, n=2, max_rounds=2).run(tmp_path)

    rounds = [candidate.round for candidate in recorded(tmp_path, Candidate)]
    assert rounds == [1, 1, 2, 2]
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=2)]
    assert result.status == "finalised"


async def test_a_second_draft_is_asked_for_with_the_feedback_on_the_first(tmp_path):
    await _best(Echoes(), _reject, n=1, max_rounds=2).run(tmp_path)

    first, second = [candidate.response for candidate in recorded(tmp_path, Candidate)]
    assert first == TASK
    assert second.startswith(f"{TASK}\n\nA PRIOR attempt was REJECTED.")
    assert "not a prime" in second


async def test_the_verifier_is_shown_the_task_and_the_candidate(tmp_path):
    best = BestOfNVerified(
        TASK, drafter=Says("7"), verify=verify_by_model(Echoes(), PROMPTS), prompts=PROMPTS
    )

    await best.run(tmp_path)

    asked = recorded(tmp_path, Verdict)[0].summary
    assert f"TASK:\n{TASK}\n\nANSWER:\n7" in asked


async def test_a_drafter_that_fails_gives_a_candidate_that_says_so(tmp_path):
    result = await _best(Raises(), _reject, n=2, max_rounds=1).run(tmp_path)

    drafted = [candidate.response for candidate in recorded(tmp_path, Candidate)]
    assert drafted == ["(draft failed: RuntimeError)"] * 2
    assert recorded(tmp_path, ModelUsage) == []
    assert result.status == "finalised"


def test_fewer_than_one_candidate_is_refused():
    with pytest.raises(ValueError, match="n must be >= 1, got 0"):
        _best(Says("7"), _accept, n=0)
