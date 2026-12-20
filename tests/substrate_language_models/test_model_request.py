# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that DeterministicResponder.respond matches call_responder_metered byte for byte."""

from __future__ import annotations

import pytest

from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from tests.support.frozen_model_calls import call_responder_metered

_PROMPT = "summarise the three retry paths and say which one failed"
_SYSTEM = "you are a terse incident analyst; name the sequence number"


@pytest.mark.asyncio
@pytest.mark.parametrize("system", ["", _SYSTEM], ids=["empty-system", "non-empty-system"])
async def test_respond_is_byte_identical_to_call_responder_metered(system: str) -> None:
    responder = DeterministicResponder(seed=395)

    old_text, old_usage = await call_responder_metered(responder, _PROMPT, system=system)
    new = await responder.respond(ModelRequest(prompt=_PROMPT, system=system))

    assert isinstance(new, ModelResponse)
    assert isinstance(new.usage, ModelUsage)

    assert new.text == old_text

    assert new.usage == old_usage
    assert new.usage.model == old_usage.model == "DeterministicResponder"
    assert new.usage.prompt_tokens == old_usage.prompt_tokens
    assert new.usage.completion_tokens == old_usage.completion_tokens
    assert new.usage.wall_ms == old_usage.wall_ms == 0
    assert new.usage.estimated == old_usage.estimated is True


@pytest.mark.asyncio
async def test_respond_system_changes_the_prompt() -> None:
    responder = DeterministicResponder(seed=395)

    bare = await responder.respond(ModelRequest(prompt=_PROMPT))
    with_system = await responder.respond(ModelRequest(prompt=_PROMPT, system=_SYSTEM))

    assert bare.text != with_system.text
    assert with_system.usage.prompt_tokens > bare.usage.prompt_tokens
