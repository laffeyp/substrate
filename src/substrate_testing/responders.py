# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The respond_to methods that session-topology test doubles borrow to answer a ModelRequest."""

from __future__ import annotations

from typing import Any

from substrate_language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    joined_prompt,
)


async def plain_respond_to(self: Any, request: ModelRequest) -> ModelResponse:
    joined = joined_prompt(request.system, request.prompt)
    text = self._reply(joined)
    usage = ModelUsage(
        model=str(getattr(self, "_model", type(self).__name__)),
        prompt_tokens=len(joined.split()),
        completion_tokens=len(text.split()),
        wall_ms=0,
        estimated=True,
    )
    return ModelResponse(text=text, usage=usage)


async def arespond_respond_to(self: Any, request: ModelRequest) -> ModelResponse:
    joined = joined_prompt(request.system, request.prompt)
    text = await self.arespond(joined)
    usage = ModelUsage(
        model=str(getattr(self, "_model", type(self).__name__)),
        prompt_tokens=len(joined.split()),
        completion_tokens=len(text.split()),
        wall_ms=0,
        estimated=True,
    )
    return ModelResponse(text=text, usage=usage)


async def channel_respond_to(self: Any, request: ModelRequest) -> ModelResponse:
    text = (
        await self.arespond(request.prompt, system=request.system)
        if request.system
        else await self.arespond(joined_prompt(request.system, request.prompt))
    )
    usage = ModelUsage(
        model=str(getattr(self, "_model", type(self).__name__)),
        prompt_tokens=len(joined_prompt(request.system, request.prompt).split()),
        completion_tokens=len(text.split()),
        wall_ms=0,
        estimated=True,
    )
    return ModelResponse(text=text, usage=usage)
