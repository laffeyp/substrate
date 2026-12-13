# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Frozen copy of the pre-stage-6 model-call seam (`call_responder` family), preserved as the
byte-identity reference after the live functions were removed in card 407c. Do not edit to track
live code; it is the 'before.' Mirrors the pre*.py snapshot convention."""

import asyncio

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_call import ModelUsage, Responder, joined_prompt


def _has_system_channel(responder: object) -> bool:
    return bool(getattr(responder, "system_channel", False))


async def call_responder(responder: Responder, prompt: str, *, system: str = "") -> str:
    if system and _has_system_channel(responder):
        return str(await responder.arespond(prompt, system=system))  # type: ignore[attr-defined]
    prompt = joined_prompt(system, prompt)
    arespond = getattr(responder, "arespond", None)
    if callable(arespond):
        return str(await arespond(prompt))
    if isinstance(responder, DeterministicResponder):
        return responder.respond(prompt)
    return await asyncio.to_thread(responder.respond, prompt)


async def call_responder_metered(
    responder: Responder, prompt: str, *, system: str = ""
) -> tuple[str, ModelUsage]:
    ametered = getattr(responder, "arespond_metered", None)
    if callable(ametered):
        if system and _has_system_channel(responder):
            text, usage = await ametered(prompt, system=system)
        else:
            text, usage = await ametered(joined_prompt(system, prompt))
        return str(text), usage
    text = await call_responder(responder, prompt, system=system)
    model = str(getattr(responder, "_model", type(responder).__name__))
    usage = ModelUsage(
        model=model,
        prompt_tokens=len(joined_prompt(system, prompt).split()),
        completion_tokens=len(text.split()),
        wall_ms=0,
        estimated=True,
    )
    return text, usage
