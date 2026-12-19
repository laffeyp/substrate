# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`input_producer`, the Producer through which an event from outside a run reaches its Bus."""

from __future__ import annotations

from collections.abc import AsyncIterator
from enum import StrEnum

from msgspec import Struct

from ..utils import kebab
from .producer import Producer


async def _input[Out](event: Out) -> AsyncIterator[Out]:
    yield event


def input_producer[Out: Struct](
    *emits: type[Out], name: StrEnum | None = None
) -> Producer[Out, Out]:
    return Producer(
        _input,
        emits,
        key="-".join(kebab(event_type.__name__) for event_type in emits),
        deterministic=True,
        name=name,
    )
