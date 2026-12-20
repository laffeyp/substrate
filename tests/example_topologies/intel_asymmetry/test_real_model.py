# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that the analysts' calls are read from its answers and recorded."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.intel_asymmetry import JointCall
from example_topologies.intel_asymmetry.ci_configuration import ANSWERS
from example_topologies.intel_asymmetry.command_line import main
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(240)
def test_an_analyst_makes_a_calibrated_call(tmp_path):
    require_models(MODEL)

    assert main(["--root", str(tmp_path / "run"), "--model", MODEL, "--rounds", "2"]) == 0

    calls = recorded(tmp_path / "run", JointCall)
    assert calls
    assert all(0 <= call.confidence <= 100 for call in calls)
    assert any(turn.text not in ANSWERS for turn in recorded(tmp_path / "run", Turn))
