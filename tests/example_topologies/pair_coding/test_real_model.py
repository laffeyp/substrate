# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live navigator's suggestion is carried to the live driver's next chunk."""

import msgspec
import pytest

from example_topologies.pair_coding import CodeChunk, Suggestion
from example_topologies.pair_coding.command_line import main
from example_topologies.pair_coding.topology import DriverTurn
from substrate import read_record
from substrate_language_models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"


@pytest.mark.timeout(180)
def test_the_suggestion_of_the_model_reaches_the_driver(tmp_path):
    require_models(_MODEL)

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, "--chunks", "2"])

    assert exit_code == 0
    assert {usage.model for usage in recorded(tmp_path, ModelUsage)} == {_MODEL}
    suggestions = recorded(tmp_path, Suggestion)
    [next_chunk] = firings(list(read_record(tmp_path)), "next-chunk")
    turn = msgspec.convert(next_chunk["payload"]["resolved_input"], DriverTurn)
    assert all(chunk.text for chunk in recorded(tmp_path, CodeChunk))
    assert len(suggestions) == 2
    assert suggestions[0].rationale
    assert turn.suggestion == suggestions[0]
