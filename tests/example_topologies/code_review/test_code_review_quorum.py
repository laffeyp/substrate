# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a code review reaches its end at any quorum, also when reviewers fail."""

import pytest
from click.testing import CliRunner

from substrate import RunStatus, assert_replayable, first_divergence
from substrate_command_line import main
from substrate_command_line.utils import EXIT_OK
from substrate.event.lifecycle import ProducerFailed
from substrate_language_models.deterministic_responder import DeterministicResponder
from example_topologies.code_review import DEFAULT_ROLES, code_review_topology
from example_topologies.code_review.ci_configuration import RECORDS
from example_topologies.code_review.topology import VerdictRendered
from tests.support.model_call_stubs import Raises
from tests.support.recorded_events import recorded


def _review(*, quorum=3, failing=()):
    reviewers = {
        role: Raises() if role in failing else DeterministicResponder(seed=seed)
        for seed, role in enumerate(DEFAULT_ROLES)
    }
    return code_review_topology(
        "def f(x):\n    return x / 0\n",
        responders=reviewers,
        judge=DeterministicResponder(seed=99),
        quorum=quorum,
    )


def _failed_reviewers(root):
    return sorted(event.producer.kind for event in recorded(root, ProducerFailed))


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


@pytest.mark.parametrize("quorum", [1, 5])
async def test_the_verdict_rests_on_at_least_a_quorum_of_critiques(tmp_path, quorum):
    result = await _review(quorum=quorum).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.n_critiques >= quorum


async def test_two_reviews_write_the_same_events(tmp_path):
    await _review().run(tmp_path / "first")
    await _review().run(tmp_path / "second")

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


async def test_the_decisions_of_a_review_replay(tmp_path):
    await _review().run(tmp_path)

    assert assert_replayable(tmp_path, "2").decisions_verified > 0


@pytest.mark.parametrize(
    ("command", "shown"),
    [
        (["tail"], "substrate.RunFinalised"),
        (["replay", "--level", "2"], "[OK] Level 2 replay successful."),
    ],
)
def test_the_command_line_reads_the_committed_record(command, shown):
    result = CliRunner().invoke(main, [*command, str(RECORDS / "ci_mode.record")])

    assert result.exit_code == EXIT_OK, result.output
    assert shown in result.output
