# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Stub model Responders that raise, answer or keep what they are asked, and a body's drain."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable

from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage

USAGE = ModelUsage(model="stub", prompt_tokens=3, completion_tokens=2, wall_ms=0, estimated=True)


class Raises:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        raise RuntimeError("model unreachable")


class Says:
    def __init__(self, text: str) -> None:
        self._text = text

    async def respond(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(text=self._text, usage=USAGE)


class Remembers(Says):
    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.requests: list[ModelRequest] = []

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.requests.append(request)
        return await super().respond(request)


def drain(
    body: Callable[[dict[str, object]], AsyncIterator[object]], given: dict[str, object]
) -> list[object]:
    async def collect() -> list[object]:
        return [event async for event in body(given)]

    return asyncio.run(collect())
