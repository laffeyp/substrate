# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model finds real flaws and that its pair still stops at its last attempt."""

import pytest

from example_topologies.adversarial_pair import Artifact, Challenge
from example_topologies.adversarial_pair.command_line import main
from substrate.event.lifecycle import InjectionApplied
from substrate_language_models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"


@pytest.mark.timeout(180)
def test_the_model_names_a_flaw_in_each_version_until_the_attempts_are_spent(tmp_path):
    require_models(_MODEL)

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, "--max-attempts", "2"])

    assert exit_code == 0
    assert {usage.model for usage in recorded(tmp_path, ModelUsage)} == {_MODEL}
    challenges = recorded(tmp_path, Challenge)
    assert [artifact.version for artifact in recorded(tmp_path, Artifact)] == [0, 1, 2]
    assert [challenge.version for challenge in challenges] == [0, 1, 2]
    assert all(len(challenge.issue) > 15 for challenge in challenges)
    assert len(recorded(tmp_path, InjectionApplied)) == 3
