# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The respond_to methods that session-topology test doubles borrow to answer a ModelRequest."""

from __future__ import annotations

from typing import Protocol

from substrate_language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    joined_prompt,
)


class _RepliesAtOnce(Protocol):
    def _reply(self, prompt: str, /) -> str: ...


class _RepliesLater(Protocol):
    async def arespond(self, prompt: str, /) -> str: ...


class _HasSystemChannel(Protocol):
    async def arespond(self, prompt: str, /, *, system: str = ...) -> str: ...


def _estimated_response(responder: object, sent: str, text: str) -> ModelResponse:
    usage = ModelUsage(
        model=str(getattr(responder, "_model", type(responder).__name__)),
        prompt_tokens=len(sent.split()),
        completion_tokens=len(text.split()),
        wall_ms=0,
        estimated=True,
    )
    return ModelResponse(text=text, usage=usage)


async def plain_respond_to(self: _RepliesAtOnce, request: ModelRequest) -> ModelResponse:
    sent = joined_prompt(request.system, request.prompt)
    return _estimated_response(self, sent, self._reply(sent))


async def arespond_respond_to(self: _RepliesLater, request: ModelRequest) -> ModelResponse:
    sent = joined_prompt(request.system, request.prompt)
    return _estimated_response(self, sent, await self.arespond(sent))


async def channel_respond_to(self: _HasSystemChannel, request: ModelRequest) -> ModelResponse:
    given = {"system": request.system} if request.system else {}
    text = await self.arespond(request.prompt, **given)
    return _estimated_response(self, joined_prompt(request.system, request.prompt), text)
