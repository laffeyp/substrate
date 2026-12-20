# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model works out a sum with the calculator's tools."""

import pytest

from example_topologies.tool_loop.command_line import main
from example_topologies.tool_loop import FinalAnswer, ToolResult
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"


@pytest.mark.timeout(180)
def test_the_model_answers_a_task_the_stand_in_does_not_know(tmp_path):
    require_models(_MODEL)
    task = ["--task", "Use the tools to work out (7 + 8) * 3."]

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, *task])

    results = [(result.tool, result.output) for result in recorded(tmp_path, ToolResult)]
    (answer,) = recorded(tmp_path, FinalAnswer)
    assert exit_code == 0
    assert ("mul", 45) in results
    assert "45" in answer.text
