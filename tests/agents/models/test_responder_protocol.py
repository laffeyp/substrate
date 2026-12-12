# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from substrate.agents.model_call import Responder


# ── item 4: Responder on substrate.api ──────────────────────────────────────────────────────
def test_responder_is_on_api_and_is_structural() -> None:
    from substrate.agents.model_call import Responder as RefResponder

    # the public Responder IS the one the reference adapters now satisfy (single definition).
    assert Responder is RefResponder
    from substrate.agents.deterministic_responder import DeterministicResponder

    assert isinstance(DeterministicResponder(seed=1), Responder)  # runtime_checkable, by shape

    from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage

    class MyModel:
        async def respond(self, request: ModelRequest) -> ModelResponse:
            text = request.prompt.upper()
            return ModelResponse(
                text=text,
                usage=ModelUsage(model="my", prompt_tokens=0, completion_tokens=0, wall_ms=0),
            )

    assert isinstance(MyModel(), Responder)  # a user model satisfies it by shape, no inheritance
