# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""At the step budget the model's last answer keeps the mark for an unverified run."""

from __future__ import annotations

import pytest

from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from example_topologies.tool_loop.events import FinalAnswer
from example_topologies.tool_loop.model_step import model_step


class _Done:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(text="All done.", usage=ModelUsage("stub", 1, 1, 0, True))


@pytest.mark.parametrize(
    ("exit_code", "expected"),
    [(1, "[unverified — last run exited non-zero] All done."), (0, "All done.")],
)
async def test_a_wrap_up_after_a_failed_command_is_marked(exit_code: int, expected: str) -> None:
    ran = {"call_id": "c3", "tool": "bash", "step": 3, "output": {"exit": exit_code, "stdout": ""}}
    results = [ran]
    step = model_step(_Done(), {}, "build it")
    (answer,) = [event async for event in step({"step": 4, "results": results, "final": True})]
    assert isinstance(answer, FinalAnswer)
    assert answer.text == expected
