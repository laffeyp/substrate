# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that its answers are recorded before the pause, and the run goes on."""

import pytest

from example_topologies.pipeline import Recovered, Transformed
from example_topologies.pipeline.command_line import main
from substrate_language_models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "llama3.2:1b"


@pytest.mark.realmodel
@pytest.mark.timeout(120)
def test_a_model_transforms_the_sound_rows_and_the_operator_recovers_the_other(tmp_path):
    require_models(MODEL)
    command = ["--model", MODEL, "--root", str(tmp_path / "run")]

    paused, resumed = main(command), main([*command, "--override", "2"])

    transformed = recorded(tmp_path / "run", Transformed)
    assert (paused, resumed) == (2, 0)
    assert {row.row for row in transformed} == {0, 1}
    assert all(row.out.strip() for row in transformed)
    assert [usage.model for usage in recorded(tmp_path / "run", ModelUsage)] == [MODEL] * 2
    assert recorded(tmp_path / "run", Recovered) == [Recovered(row=2, by="operator")]
