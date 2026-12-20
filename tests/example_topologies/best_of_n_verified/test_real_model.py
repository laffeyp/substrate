# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that its drafts are verified by the model, and the run is decided."""

import pytest

from example_topologies.best_of_n_verified.command_line import main
from substrate_language_models.model_call import ModelUsage
from example_topologies.best_of_n import Exhausted, Solved, Verdict
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(240)
def test_a_model_drafts_and_verifies_until_the_run_is_decided(tmp_path):
    require_models(MODEL)
    task = ["--task", "Name one prime number between 10 and 20."]

    main(["--model", MODEL, "--candidates", "2", *task, "--root", str(tmp_path / "run")])

    verdicts = recorded(tmp_path / "run", Verdict)
    solved, exhausted = recorded(tmp_path / "run", Solved), recorded(tmp_path / "run", Exhausted)
    assert {verdict.source for verdict in verdicts} == {"model"}
    assert not any("verify failed" in verdict.summary for verdict in verdicts)
    assert {usage.model for usage in recorded(tmp_path / "run", ModelUsage)} == {MODEL}
    assert len(solved) + len(exhausted) == 1
