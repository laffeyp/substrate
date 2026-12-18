# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Emits a Repair whose status alternates by round or is the one the caller gives."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from typing import Any

from msgspec import Struct

from substrate.models.model_call import Responder, ModelRequest

_Factory = Callable[[], Any]

REPAIR_OK = "ok"
REPAIR_MISALIGNED = "misaligned"


class Repair(Struct, frozen=True):
    status: str
    note: str
    round: int


def repair_factory(
    responder: Responder, *, ci_status: str = REPAIR_OK, alternate: bool = False
) -> _Factory:
    async def detect(inp: Any) -> AsyncIterator[Repair]:
        rnd = int(inp.get("round", 0)) if hasattr(inp, "get") else 0
        _ = await responder.respond(ModelRequest(prompt="scan the latest turn for misalignment"))
        status = (REPAIR_MISALIGNED if rnd % 2 == 0 else REPAIR_OK) if alternate else ci_status
        note = "" if status == REPAIR_OK else "deterministic misalignment cue (round parity)"
        yield Repair(status=status, note=note, round=rnd)

    return lambda: detect
