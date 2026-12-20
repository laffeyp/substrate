# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that both prisoners decide and their decisions are recorded."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.prisoners_dilemma import Decision
from example_topologies.prisoners_dilemma.ci_configuration import ANSWERS
from example_topologies.prisoners_dilemma.command_line import main
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(180)
def test_both_prisoners_decide(tmp_path):
    require_models(MODEL)

    assert main(["--root", str(tmp_path / "run"), "--model", MODEL]) == 0

    assert [decision.prisoner for decision in recorded(tmp_path / "run", Decision)] == [1, 2]
    assert any(turn.text not in ANSWERS for turn in recorded(tmp_path / "run", Turn))
