# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Predicate type alias, a callable from Ctx to bool, and the `completed` combinator."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from ..event.kinds import PRODUCER_COMPLETED

if TYPE_CHECKING:
    from ..producer.definition import Producer
    from ..termination.policy import TermContext
    from ..trigger.context import Ctx


# NOTE: This seems a little odd to me here. What does this export? Complete it? Why doesn't it
# export an actual predicate? .... Whatever is in this file, this is not what a predicate is..... A
# predicate is a rule over a year. This is like a type and a function... Nothing is modeled here
# that is an actual predicate As far as I can tell....

type Predicate[E] = Callable[[Ctx[E]], bool]


def completed(p: "Producer[Any, Any]") -> Callable[[TermContext], bool]:

    def when(context: TermContext) -> bool:
        event = context.event
        return (
            event is not None
            and event.kind == PRODUCER_COMPLETED
            and isinstance(event.payload, dict)
            and event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
