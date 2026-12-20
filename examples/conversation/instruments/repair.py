# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that calls for repair after each Turn of an even round: a cue, not a judgment."""

from __future__ import annotations

from collections.abc import AsyncIterator
from enum import StrEnum

from msgspec import Struct

from substrate import Producer, Route, Slot, Topology, Trigger

from ..events import Turn

MISALIGNMENT_NOTE = "deterministic misalignment cue (round parity)"


class RepairStatus(StrEnum):
    OK = "ok"
    MISALIGNED = "misaligned"


class Repair(Struct, frozen=True):
    status: RepairStatus
    note: str
    round: int


REPAIR = Slot(of=Repair)


async def detect_misalignment(turn: Turn) -> AsyncIterator[Repair]:
    if turn.round % 2 == 0:
        yield Repair(status=RepairStatus.MISALIGNED, note=MISALIGNMENT_NOTE, round=turn.round)
    else:
        yield Repair(status=RepairStatus.OK, note="", round=turn.round)


class RepairDetector(Topology):
    def __init__(self) -> None:
        detector = Producer(detect_misalignment, (Repair,), deterministic=True)
        super().__init__(
            producers=(detector,),
            triggers=(Trigger(on=Turn, start=detector, input=lambda context: context.event),),
            routes=(Route(on=Repair, into=REPAIR, transform=lambda repair: repair),),
        )
