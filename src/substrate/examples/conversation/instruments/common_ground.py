# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Emits the last three turns, cut to 40 characters each, as a conversation's common ground."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import Any

from msgspec import Struct

from substrate.models.model_call import Responder, ModelRequest

_Factory = Callable[[], Any]


class CommonGround(Struct, frozen=True):
    facts: tuple[str, ...]
    round: int


def common_ground_factory(responder: Responder) -> _Factory:
    async def extract(inp: Any) -> AsyncIterator[CommonGround]:
        transcript = inp.get("transcript", []) if hasattr(inp, "get") else []
        rnd = int(inp.get("round", 0)) if hasattr(inp, "get") else 0
        _ = await responder.respond(
            ModelRequest(prompt=f"update common ground from {len(transcript)} turns")
        )
        facts = tuple(f"S{t['speaker']}: {str(t['text'])[:40]}" for t in transcript[-3:])
        yield CommonGround(facts=facts, round=rnd)

    return lambda: extract
