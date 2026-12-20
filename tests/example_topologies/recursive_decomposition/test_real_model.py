# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model solves the subtasks of the last depth and no others."""

import pytest

from example_topologies.recursive_decomposition import SolutionReached, SubtaskProposed
from example_topologies.recursive_decomposition.command_line import main
from substrate_language_models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "llama3.2:1b"


@pytest.mark.timeout(180)
def test_the_model_solves_the_subtasks_of_the_last_depth(tmp_path):
    require_models(_MODEL)

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, "--depth", "2", "--fanout", "2"])

    assert exit_code == 0
    assert {usage.model for usage in recorded(tmp_path, ModelUsage)} == {_MODEL}
    assert max(subtask.depth for subtask in recorded(tmp_path, SubtaskProposed)) == 2
    assert recorded(tmp_path, SolutionReached)
