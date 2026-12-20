# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that the instruments record events only in the run they listen to."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.conversation.instruments import CommonGround, Grade, Repair
from example_topologies.natural_conversation.command_line import main
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "llama3.2:1b"


@pytest.mark.realmodel
@pytest.mark.timeout(600)
def test_only_the_run_with_instruments_holds_their_events(tmp_path):
    require_models(MODEL)
    flags = ["--model", MODEL, "--rounds", "3"]

    assert main(["--root", str(tmp_path / "with"), *flags]) == 0
    assert main(["--root", str(tmp_path / "bare"), *flags, "--bare"]) == 0

    for finding in (CommonGround, Repair, Grade):
        assert recorded(tmp_path / "with", finding)
        assert recorded(tmp_path / "bare", finding) == []
    for run in ("with", "bare"):
        turns = recorded(tmp_path / run, Turn)
        assert len(turns) == 6
        assert not any(turn.text.startswith("stub[") for turn in turns)
