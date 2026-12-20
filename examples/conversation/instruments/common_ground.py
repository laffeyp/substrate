# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that keeps the last three Turns, cut short, as a conversation's common ground."""

from __future__ import annotations

from collections.abc import AsyncIterator

from msgspec import Struct

from substrate import Ctx, Producer, Route, Slot, Topology, Trigger

from ..events import TRANSCRIPT, Turn

TURNS_KEPT = 3
FACT_MAX_CHARACTERS = 40


class RecentTurns(Struct, frozen=True):
    turns: tuple[Turn, ...]


class CommonGround(Struct, frozen=True):
    facts: tuple[str, ...]
    round: int


COMMON_GROUND = Slot(of=CommonGround)


async def keep_common_ground(recent: RecentTurns) -> AsyncIterator[CommonGround]:
    facts = tuple(f"S{turn.speaker}: {turn.text[:FACT_MAX_CHARACTERS]}" for turn in recent.turns)
    yield CommonGround(facts=facts, round=recent.turns[-1].round)


def _recent_turns(context: Ctx[Turn]) -> RecentTurns:
    return RecentTurns(turns=context[TRANSCRIPT][-TURNS_KEPT:])


class CommonGroundKeeper(Topology):
    def __init__(self) -> None:
        keeper = Producer(keep_common_ground, (CommonGround,), deterministic=True)
        super().__init__(
            producers=(keeper,),
            triggers=(Trigger(on=Turn, start=keeper, input=_recent_turns),),
            routes=(Route(on=CommonGround, into=COMMON_GROUND, transform=lambda ground: ground),),
        )
