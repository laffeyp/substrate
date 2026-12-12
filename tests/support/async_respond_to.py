# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""respond_to for the ASYNC session-topology test doubles — those the frozen model-call seam served
through its `await arespond(...)` branches with a word-count `ModelUsage`. Two self-contained copies
of those two branches, so the fold's `respond_to`→`respond` rename has no frozen-oracle coupling left
to trip on:

- `arespond_respond_to` mirrors the plain-arespond branch (a double with `async def arespond(self,
  prompt)` and no `system_channel`): the frozen `call_responder` awaited `arespond(joined_prompt(
  system, prompt))`, and the metered rule counted the joined form.
- `channel_respond_to` mirrors the system-channel branch (a double with `system_channel = True` and
  `async def arespond(self, prompt, *, system="")`): the frozen `call_responder` awaited
  `arespond(prompt, system=system)` when system text was present, else `arespond(joined_prompt(...))`,
  while the metered rule still counted the joined form regardless of which route the text took.

Both reuse `joined_prompt` from the frozen seam so the `(text, usage)` they return is byte-identical
to what `call_responder_metered` produced before stage 6."""

from __future__ import annotations

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from tests.support.frozen_model_calls import joined_prompt


async def arespond_respond_to(self, request: ModelRequest) -> ModelResponse:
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


async def channel_respond_to(self, request: ModelRequest) -> ModelResponse:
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
