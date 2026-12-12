# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""respond_to for the PLAIN session-topology test doubles — those the frozen model-call seam served
through its `to_thread(self.respond, joined_prompt(system, prompt))` fallback with a word-count
`ModelUsage` (no `arespond`, no `system_channel`, not a `DeterministicResponder`). This is a
self-contained copy of that one fallback branch: it reads the double's reply through a private
`_reply` so the fold's `respond_to`→`respond(request)` rename cannot collide with the double's own
method, and it reuses `joined_prompt` from the frozen seam so the `(text, usage)` it returns is
byte-identical to what `call_responder_metered` produced before stage 6."""

from __future__ import annotations

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from tests.support.frozen_model_calls import joined_prompt


async def plain_respond_to(self, request: ModelRequest) -> ModelResponse:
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
