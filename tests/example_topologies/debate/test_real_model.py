# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that both sides of the debate speak and no turn repeats another."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.debate.command_line import main
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(240)
def test_the_debate_moves_on_without_echo(tmp_path):
    require_models(MODEL)

    assert main(["--root", str(tmp_path / "run"), "--model", MODEL, "--rounds", "2"]) == 0

    turns = recorded(tmp_path / "run", Turn)
    assert [turn.speaker for turn in turns] == [1, 2, 1, 2]
    assert len({turn.text for turn in turns}) == len(turns)
    assert not any(turn.text.startswith("stub[") for turn in turns)
