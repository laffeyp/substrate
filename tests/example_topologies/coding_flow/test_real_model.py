# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on live models that every draft is tested by the gate, and the flow comes to an end."""

import pytest

from example_topologies.best_of_n import Candidate, Exhausted, Solved, Verdict
from example_topologies.coding_flow.command_line import main
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODELS = ["qwen2.5-coder:7b", "qwen2.5:7b-instruct"]


@pytest.mark.realmodel
@pytest.mark.timeout(600)
def test_models_write_until_a_program_passes_or_the_rounds_end(tmp_path):
    require_models(*MODELS)

    main(["--model", *MODELS, "--candidates", "2", "--timeout", "180", "--root", str(tmp_path)])

    drafted = {(draft.round, draft.slot) for draft in recorded(tmp_path, Candidate)}
    tested = {(verdict.round, verdict.slot) for verdict in recorded(tmp_path, Verdict)}
    ends = recorded(tmp_path, Solved) + recorded(tmp_path, Exhausted)
    assert drafted
    assert tested == drafted
    assert len(ends) == 1
