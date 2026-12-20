# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the answers of a test double that borrows one of the three respond_to methods."""

from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate_testing.responders import (
    arespond_respond_to,
    channel_respond_to,
    plain_respond_to,
)

_REQUEST = ModelRequest(prompt="how deep", system="be brief")


class Plain:
    respond = plain_respond_to

    def _reply(self, prompt):
        return f"heard {prompt}"


class Later:
    respond = arespond_respond_to
    _model = "stand-in:1b"

    async def arespond(self, prompt):
        return f"heard {prompt}"


class Channel:
    respond = channel_respond_to

    async def arespond(self, prompt, *, system="none"):
        return f"{system}: {prompt}"


async def test_a_plain_double_is_sent_the_system_text_before_the_prompt():
    assert await Plain().respond(_REQUEST) == ModelResponse(
        text="heard be brief\n\nhow deep",
        usage=ModelUsage("Plain", prompt_tokens=4, completion_tokens=5, wall_ms=0, estimated=True),
    )


async def test_a_double_may_answer_later_and_name_its_model():
    response = await Later().respond(_REQUEST)

    assert response.text == "heard be brief\n\nhow deep"
    assert response.usage.model == "stand-in:1b"


async def test_a_double_with_a_system_channel_is_sent_the_two_apart():
    response = await Channel().respond(_REQUEST)

    assert response.text == "be brief: how deep"
    assert response.usage.prompt_tokens == 4


async def test_a_double_with_a_system_channel_is_sent_no_empty_system_text():
    response = await Channel().respond(ModelRequest(prompt="how deep"))

    assert response.text == "none: how deep"
