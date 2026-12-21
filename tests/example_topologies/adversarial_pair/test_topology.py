# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the writer revises once for each attempt, on the flaw the finder named."""

import msgspec

from example_topologies.adversarial_pair import AdversarialPair, Artifact, Challenge
from example_topologies.adversarial_pair.topology import Assignment
from example_topologies.prompts import prompt_environment
from substrate import all_divergences, assert_replayable
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import InjectionApplied
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelUsage
from substrate_testing.time_budget import run_as_recorded
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

_PROMPTS = prompt_environment("example_topologies.adversarial_pair")


def _pair(max_attempts):
    return AdversarialPair(
        writer=DeterministicResponder(seed=1),
        finder=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
        max_attempts=max_attempts,
        deterministic=True,
    )


async def test_the_writer_revises_once_for_each_attempt(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _pair(max_attempts=3))

    assert [artifact.version for artifact in recorded(tmp_path, Artifact)] == [0, 1, 2, 3]
    assert [challenge.version for challenge in recorded(tmp_path, Challenge)] == [0, 1, 2, 3]
    assert len(recorded(tmp_path, ModelUsage)) == 8
    assert len(firings(events, "refine")) == 3
    assert events[-1]["kind"] == RUN_FINALISED


async def test_a_revision_is_given_the_artifact_and_the_flaw_found_in_it(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _pair(max_attempts=2))

    given = [
        msgspec.convert(firing["payload"]["resolved_input"], Assignment)
        for firing in firings(events, "refine")
    ]
    assert [revision.prior for revision in given] == recorded(tmp_path, Artifact)[:2]
    assert [revision.challenge for revision in given] == recorded(tmp_path, Challenge)[:2]
    assert len(recorded(tmp_path, InjectionApplied)) == 3


async def test_two_runs_write_the_same_events(tmp_path):
    first = await run_as_recorded(tmp_path / "first", lambda: _pair(max_attempts=4))
    second = await run_as_recorded(tmp_path / "second", lambda: _pair(max_attempts=4))

    assert all_divergences(first, second) == []


async def test_a_finder_that_says_nothing_finds_no_flaw(tmp_path):
    silent = AdversarialPair(
        writer=DeterministicResponder(seed=1),
        finder=DeterministicResponder(menu=[" \n"]),
        prompts=_PROMPTS,
        max_attempts=0,
    )

    await run_as_recorded(tmp_path, lambda: silent)

    assert recorded(tmp_path, Challenge) == [
        Challenge(issue="no flaw found", severity=1, version=0)
    ]


async def test_a_flaw_has_a_severity_from_one_to_three_that_reaches_the_writer(tmp_path):
    events = await run_as_recorded(tmp_path, lambda: _pair(max_attempts=3))

    found = [challenge.severity for challenge in recorded(tmp_path, Challenge)]
    given = [
        firing["payload"]["resolved_input"]["challenge"]["severity"]
        for firing in firings(events, "refine")
    ]
    assert set(found) <= {1, 2, 3}
    assert given == found[:3]


def test_the_revision_prompt_quotes_the_artifact_and_the_flaw():
    prompt = _PROMPTS.get_template("revise.j2").render(artifact="Tides rise.", flaw="Too short.")

    assert prompt == (
        "Here is an artifact:\nTides rise.\n\nA reviewer found this flaw: Too short.\n"
        "Revise the artifact to fix it; reply with only the revised artifact."
    )


def test_the_finders_prompt_ends_with_the_artifact():
    prompt = _PROMPTS.get_template("find.j2").render(artifact="Tides rise.")

    assert prompt == (
        "Name the single worst flaw in this artifact in one short sentence:\nTides rise."
    )


async def test_a_pair_is_deterministic_unless_told_otherwise(tmp_path):
    pair = AdversarialPair(
        writer=DeterministicResponder(seed=1),
        finder=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
    )

    await pair.run(tmp_path)

    assert_replayable(tmp_path, "3a")
