# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Predicate, a rule over a context that answers yes or no and combines with other rules."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, TYPE_CHECKING

import msgspec

from ..event.kinds import PRODUCER_COMPLETED
from ..event.lifecycle import ProducerCompleted

if TYPE_CHECKING:
    from ..producer.producer import Producer
    from ..termination.policy import TermContext


@dataclass(frozen=True)
class Predicate[C]:
    rule: Callable[[C], bool]

    @property
    def name(self) -> str | None:
        declared: str = getattr(self.rule, "__name__", "<lambda>")
        return None if declared == "<lambda>" else declared

    def __call__(self, context: C) -> bool:
        return self.rule(context)

    def __and__(self, other: Callable[[C], bool]) -> Predicate[C]:
        return Predicate(lambda context: self(context) and other(context))

    def __or__(self, other: Callable[[C], bool]) -> Predicate[C]:
        return Predicate(lambda context: self(context) or other(context))

    def __invert__(self) -> Predicate[C]:
        return Predicate(lambda context: not self(context))


always: Predicate[object] = Predicate(lambda _context: True)


def completed(producer: Producer[Any, Any]) -> Predicate[TermContext]:

    def has_completed(context: TermContext) -> bool:
        event = context.event
        if event is None or event.kind != PRODUCER_COMPLETED:
            return False
        return msgspec.convert(event.payload, ProducerCompleted).producer.kind == producer.kind

    return Predicate(has_completed)
