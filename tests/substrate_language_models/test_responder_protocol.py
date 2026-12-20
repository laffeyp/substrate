# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that Responder is a structural protocol any class with respond satisfies."""

from substrate_language_models.model_call import Responder


def test_responder_is_on_api_and_is_structural() -> None:
    from substrate_language_models.model_call import Responder as RefResponder

    assert Responder is RefResponder
    from substrate_language_models.deterministic_responder import DeterministicResponder

    assert isinstance(DeterministicResponder(seed=1), Responder)

    from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage

    class MyModel:
        async def respond(self, request: ModelRequest) -> ModelResponse:
            text = request.prompt.upper()
            return ModelResponse(
                text=text,
                usage=ModelUsage(model="my", prompt_tokens=0, completion_tokens=0, wall_ms=0),
            )

    assert isinstance(MyModel(), Responder)
