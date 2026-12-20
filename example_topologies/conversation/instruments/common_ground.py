# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that keeps the last three Turns, cut short, as a conversation's common ground."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable

from jinja2 import Environment
from msgspec import Struct

from substrate import Ctx, Route, Slot
from substrate_language_models.model_call import ModelRequest, Responder

from ..events import TRANSCRIPT, Turn
from .instrument import Instrument, InstrumentName

TURNS_KEPT = 3
FACT_MAX_CHARACTERS = 40


class Transcript(Struct, frozen=True):
    turns: tuple[Turn, ...]


class CommonGround(Struct, frozen=True):
    facts: tuple[str, ...]
    round: int


COMMON_GROUND = Slot(of=CommonGround)


class CommonGroundKeeper(Instrument):
    def __init__(
        self, responder: Responder, *, prompts: Environment, deterministic: bool = False
    ) -> None:
        super().__init__(
            InstrumentName.COMMON_GROUND,
            _keeper(responder, prompts),
            emits=(CommonGround,),
            input=_transcript,
            routes=(Route(on=CommonGround, into=COMMON_GROUND, transform=lambda ground: ground),),
            deterministic=deterministic,
        )


def _transcript(context: Ctx[Turn]) -> Transcript:
    return Transcript(turns=context[TRANSCRIPT])


def _keeper(
    responder: Responder, prompts: Environment
) -> Callable[[Transcript], AsyncIterator[CommonGround]]:

    async def keep_common_ground(transcript: Transcript) -> AsyncIterator[CommonGround]:
        turns = transcript.turns
        prompt = prompts.get_template("common_ground.j2").render(turns=turns)
        await responder.respond(ModelRequest(prompt=prompt))
        yield CommonGround(
            facts=tuple(
                f"S{turn.speaker}: {turn.text[:FACT_MAX_CHARACTERS]}"
                for turn in turns[-TURNS_KEPT:]
            ),
            round=turns[-1].round,
        )

    return keep_common_ground
