# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Card 390 byte-identity guard (refactor stage 6, the model interface).

Branch by Abstraction added `ModelRequest`, `ModelResponse` and `respond_to` BESIDE the old
`call_responder_metered` path; no call site or probe moved. The one thing that must hold before a
later card removes the old path: a `DeterministicResponder.respond_to` records the SAME text and the
SAME `ModelUsage` as `call_responder_metered` does today — otherwise the CI records every topology
pins would move. Prove it on a seeded responder for both an empty and a non-empty system."""

from __future__ import annotations

import asyncio
from typing import Any, Coroutine, TypeVar

from substrate.adapters import ModelRequest, ModelResponse
from substrate.adapters.models import (
    DeterministicResponder,
    ModelUsage,
    call_responder_metered,
)

T = TypeVar("T")


def _run(coro: Coroutine[Any, Any, T]) -> T:
    return asyncio.run(coro)


def test_respond_to_matches_metered_empty_system() -> None:
    responder = DeterministicResponder(seed=7)
    prompt = "count the words that make up this particular sentence"

    old_text, old_usage = _run(call_responder_metered(responder, prompt))
    resp = _run(responder.respond_to(ModelRequest(prompt=prompt)))

    assert isinstance(resp, ModelResponse)
    assert resp.text == old_text
    assert resp.usage == old_usage
    # the derived-usage shape the old path writes for a stand-in
    assert resp.usage.wall_ms == 0
    assert resp.usage.estimated is True
    assert resp.usage.model == "DeterministicResponder"


def test_respond_to_matches_metered_nonempty_system() -> None:
    responder = DeterministicResponder(seed=7, menu=["alpha one", "beta two three", "gamma"])
    prompt = "pick one option for the incoming request"
    system = "you are a terse selector that answers from the menu"

    old_text, old_usage = _run(call_responder_metered(responder, prompt, system=system))
    resp = _run(responder.respond_to(ModelRequest(prompt=prompt, system=system)))

    assert isinstance(resp, ModelResponse)
    assert resp.text == old_text
    assert resp.usage == old_usage
    # the usage is a whole ModelUsage, equal field for field
    assert isinstance(resp.usage, ModelUsage)
    assert resp.usage.estimated is True
    assert resp.usage.wall_ms == 0
