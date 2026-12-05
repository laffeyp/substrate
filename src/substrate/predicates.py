# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Predicate combinators (r4:923) — the common forms a Trigger's `when` reads over `Ctx[E]`.

`Predicate[E]` itself (the type alias) lives in `substrate.kernel.predicate` beside the
other kernel pieces (r4:909). This module holds the host-language callables an author
composes them from. `completed(p)` is the one landed combinator; `count_at_least` and
the other named forms r4 anticipates land as their callers need them.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from .kernel.constants import PRODUCER_COMPLETED

if TYPE_CHECKING:
    from .kernel.producer import Producer


def completed(p: "Producer[Any, Any]") -> Callable[[Any], bool]:
    """A termination/trigger predicate over the raw event: true when ``p`` completes.
    Reads the ``substrate.ProducerCompleted`` lifecycle event's ``producer.kind`` against
    ``p``'s derived kind, so no string is typed by the author."""

    def when(c: Any) -> bool:
        return (
            c.event is not None
            and getattr(c.event, "kind", "") == PRODUCER_COMPLETED
            and isinstance(getattr(c.event, "payload", None), dict)
            and c.event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
