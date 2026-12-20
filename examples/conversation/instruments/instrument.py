# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An instrument: a Producer that listens to every Turn and whose findings may be kept in Slots."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Iterable
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate import Ctx, Producer, Route, Topology, Trigger

from ..events import Turn


class Instrument(Topology):
    def __init__[Given: Struct, Finding: Struct](
        self,
        name: StrEnum,
        body: Callable[[Given], AsyncIterator[Finding]],
        *,
        emits: tuple[type[Finding], ...],
        input: Callable[[Ctx[Turn]], Given],
        routes: Iterable[Route[Any, Any]] = (),
        deterministic: bool = False,
    ) -> None:
        listener = Producer(body, emits, name=name, deterministic=deterministic)
        super().__init__(
            producers=(listener,),
            triggers=(Trigger(on=Turn, start=listener, input=input, name=name),),
            routes=tuple(routes),
        )


class InstrumentName(StrEnum):
    COMMON_GROUND = "common-ground"
    REPAIR = "repair"
    GRADER = "grader"
