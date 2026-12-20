# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that says after each Turn whether the conversation needs repair: a set cue."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from substrate import Route, Slot
from substrate_language_models.model_call import ModelRequest, Responder

from ..events import Turn
from .instrument import Instrument, InstrumentName

MISALIGNMENT_NOTE = "deterministic misalignment cue (round parity)"


class RepairStatus(StrEnum):
    OK = "ok"
    MISALIGNED = "misaligned"


class Repair(Struct, frozen=True):
    status: RepairStatus
    note: str
    round: int


REPAIR = Slot(of=Repair)


def always(status: RepairStatus) -> Callable[[int], RepairStatus]:
    return lambda _round: status


def misaligned_in_even_rounds(round: int) -> RepairStatus:
    return RepairStatus.MISALIGNED if round % 2 == 0 else RepairStatus.OK


class RepairDetector(Instrument):
    def __init__(
        self,
        responder: Responder,
        *,
        prompts: Environment,
        status_in: Callable[[int], RepairStatus] = always(RepairStatus.OK),
        deterministic: bool = False,
    ) -> None:
        super().__init__(
            InstrumentName.REPAIR,
            _detector(responder, prompts, status_in),
            emits=(Repair,),
            input=lambda context: context.event,
            routes=(Route(on=Repair, into=REPAIR, transform=lambda repair: repair),),
            deterministic=deterministic,
        )


def _detector(
    responder: Responder, prompts: Environment, status_in: Callable[[int], RepairStatus]
) -> Callable[[Turn], AsyncIterator[Repair]]:

    async def detect_misalignment(turn: Turn) -> AsyncIterator[Repair]:
        await responder.respond(ModelRequest(prompt=prompts.get_template("repair.j2").render()))
        status = status_in(turn.round)
        note = "" if status is RepairStatus.OK else MISALIGNMENT_NOTE
        yield Repair(status=status, note=note, round=turn.round)

    return detect_misalignment
