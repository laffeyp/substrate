# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""respond_to for the PLAIN session-topology test doubles — those the frozen model-call seam
served through its `to_thread(self.respond, joined_prompt(system, prompt))` fallback with a
word-count `ModelUsage` (no `arespond`, no `system_channel`, not a `DeterministicResponder`).
This is a self-contained copy of that one fallback branch: it reads the double's reply through a
private `_reply` so the fold's `respond_to`→`respond(request)` rename cannot collide with the
double's own method, and it reuses `joined_prompt` from `model_call` so the `(text, usage)` it
returns is byte-identical to what `call_responder_metered` produced before stage 6.

respond_to for the ASYNC session-topology test doubles — those the frozen model-call seam served
through its `await arespond(...)` branches with a word-count `ModelUsage`. Two self-contained
copies of those two branches, so the fold's `respond_to`→`respond` rename has no frozen-oracle
coupling left to trip on:

- `arespond_respond_to` mirrors the plain-arespond branch (a double with `async def
  arespond(self, prompt)` and no `system_channel`): the frozen `call_responder` awaited
  `arespond(joined_prompt(system, prompt))`, and the metered rule counted the joined form.
- `channel_respond_to` mirrors the system-channel branch (a double with `system_channel = True`
  and `async def arespond(self, prompt, *, system="")`): the frozen `call_responder` awaited
  `arespond(prompt, system=system)` when system text was present, else
  `arespond(joined_prompt(...))`, while the metered rule still counted the joined form regardless
  of which route the text took.
"""

from __future__ import annotations

from typing import Any

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt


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
