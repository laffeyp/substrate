# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 395 — the byte-identity guard for the stage-6 model seam (Branch by Abstraction).

Card 395 adds `ModelRequest`, `ModelResponse` and `respond` BESIDE the old model-call path; it
removes no branch and no call site. The hard behavior guard is byte-identity: a
`DeterministicResponder.respond(ModelRequest(prompt, system))` must return a `ModelResponse` whose
`text` and `usage` are byte-identical to `call_responder_metered(responder, prompt, system=system)`
for the SAME seeded responder, so the abstraction can later replace the old path without changing one
byte of a CI record. The two cases that matter are empty `system` (folds to the bare prompt) and
non-empty `system` (DeterministicResponder has no system channel, so `joined_prompt` prefixes it).

`ModelUsage` is a frozen msgspec Struct, so `==` IS field-wise byte equality (model, prompt_tokens,
completion_tokens, wall_ms, estimated). The test asserts each field explicitly as well, so a failure
names which field diverged rather than printing two Struct reprs.
"""

from __future__ import annotations

import pytest

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from tests.support.frozen_model_calls import call_responder_metered

_PROMPT = "summarise the three retry paths and say which one failed"
_SYSTEM = "you are a terse incident analyst; name the sequence number"


@pytest.mark.asyncio
@pytest.mark.parametrize("system", ["", _SYSTEM], ids=["empty-system", "non-empty-system"])
async def test_respond_is_byte_identical_to_call_responder_metered(system: str) -> None:
    """respond == call_responder_metered on a seeded DeterministicResponder, both system cases."""
    responder = DeterministicResponder(seed=395)

    old_text, old_usage = await call_responder_metered(responder, _PROMPT, system=system)
    new = await responder.respond(ModelRequest(prompt=_PROMPT, system=system))

    assert isinstance(new, ModelResponse)
    assert isinstance(new.usage, ModelUsage)

    # text byte-identical
    assert new.text == old_text

    # usage byte-identical, field by field (named so a divergence points at the field)
    assert new.usage == old_usage
    assert new.usage.model == old_usage.model == "DeterministicResponder"
    assert new.usage.prompt_tokens == old_usage.prompt_tokens
    assert new.usage.completion_tokens == old_usage.completion_tokens
    assert new.usage.wall_ms == old_usage.wall_ms == 0
    assert new.usage.estimated == old_usage.estimated is True


@pytest.mark.asyncio
async def test_respond_system_changes_the_prompt() -> None:
    """A non-empty system is not inert: it folds into the deterministic prompt (joined_prompt), so a
    system-bearing request yields different text and a larger prompt-token count than a bare one. This
    guards against a respond that silently drops request.system."""
    responder = DeterministicResponder(seed=395)

    bare = await responder.respond(ModelRequest(prompt=_PROMPT))
    with_system = await responder.respond(ModelRequest(prompt=_PROMPT, system=_SYSTEM))

    assert bare.text != with_system.text
    assert with_system.usage.prompt_tokens > bare.usage.prompt_tokens
