# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The step budget ends the loop with one more call to the responder, offering no tools."""

import pytest

from examples.tool_loop import calculator
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.agents.tool_loop.model_step import model_step
from substrate.agents.tool_loop.topology import tool_loop_topology
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime

WRAP_UP_REPLY = "wrapped up: the sum is 2"
TOOL_LISTING = "Tools you MAY use"


@pytest.mark.timeout(15)
@pytest.mark.parametrize("native", [True, False])
async def test_wrap_up_calls_the_responder_with_no_tools(tmp_path, native):
    offered: list[int] = []
    requests: list[ModelRequest] = []

    class _Text:
        async def respond(self, request: ModelRequest) -> ModelResponse:
            requests.append(request)
            usage = ModelUsage("stub", 1, 1, 0, True)
            if TOOL_LISTING in request.prompt:
                return ModelResponse('{"name": "add", "arguments": {"a": 1, "b": 1}}', usage)
            return ModelResponse(WRAP_UP_REPLY, usage)

    class _Native(_Text):
        async def achat_tools(self, prompt: str, tools: list) -> dict:  # noqa: ANN001, ARG002
            offered.append(len(tools))
            return {
                "content": "",
                "tool_calls": [{"function": {"name": "add", "arguments": {"a": 1, "b": 1}}}],
            }

        async def achat_tools_metered(
            self,
            prompt: str,
            tools: list,
            *,
            system: str = "",  # noqa: ANN001, ARG002
        ) -> tuple[dict, ModelUsage]:
            return await self.achat_tools(prompt, tools), ModelUsage("stub", 1, 1, 0, True)

    result = await Runtime(tmp_path / "run").run(
        tool_loop_topology(
            model_step=model_step(
                _Native() if native else _Text(), calculator.CALCULATOR, "add 1 and 1"
            ),
            tools=calculator.CALCULATOR,
            deterministic=False,
            max_steps=2,
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    finals = [e for e in envs if e["kind"] == "FinalAnswer"]
    assert [e["payload"]["text"] for e in finals] == [WRAP_UP_REPLY]
    assert len([e for e in envs if e["kind"] == "ToolCall"]) == 2
    assert TOOL_LISTING not in requests[-1].prompt
    assert "add 1 and 1" in requests[-1].prompt
    assert offered == ([2, 2] if native else [])
