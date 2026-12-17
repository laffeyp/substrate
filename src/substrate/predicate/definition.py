# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Predicate combinators (r4:923) — the common forms a Trigger's `when` reads over `Ctx[E]`.

`Predicate[E]` is the callable type alias used by triggers. This module holds the host-language
callables an author composes them from. `completed(p)` is the one landed combinator;
`count_at_least` and the other named forms r4 anticipates land as their callers need them.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from .._support.kinds import PRODUCER_COMPLETED
from ..trigger.context import Ctx

if TYPE_CHECKING:
    from ..producer.definition import Producer


"""
NOTE: This seems a little odd to me here. What does this export? Complete it? Why doesn't it export an actual predicate?
.... Whatever is in this file, this is not what a predicate is..... A predicate is a rule over a year. This is like a type and a function... 
Nothing is modeled here that is an actual predicate As far as I can tell....
"""

type Predicate[E] = Callable[[Ctx[E]], bool]


def completed(p: "Producer[Any, Any]") -> Callable[[Any], bool]:

    def when(c: Any) -> bool:
        return (
            c.event is not None
            and getattr(c.event, "kind", "") == PRODUCER_COMPLETED
            and isinstance(getattr(c.event, "payload", None), dict)
            and c.event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
