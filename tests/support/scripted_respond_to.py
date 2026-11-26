"""respond_to for session-topology test doubles that implement only the pre-stage-6 respond/
arespond seam. Stage 6 moved the session to driver.respond_to(ModelRequest(...)); these inline
doubles never grew the method. Delegating to the frozen call_responder_metered makes the
(text, usage) byte-identical to what the session produced before stage 6 — the double is
unchanged, it just gains the new seam."""

from __future__ import annotations

from substrate.adapters import ModelRequest, ModelResponse
from tests.support.frozen_model_calls import call_responder_metered


async def scripted_respond_to(self, request: ModelRequest) -> ModelResponse:
    text, usage = await call_responder_metered(self, request.prompt, system=request.system)
    return ModelResponse(text=text, usage=usage)
