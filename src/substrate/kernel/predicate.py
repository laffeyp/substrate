# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Predicate type alias + combinators (r4:909). Split out of declaration.py."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from .constants import PRODUCER_COMPLETED

if TYPE_CHECKING:
    from .producer import Producer


def completed(p: "Producer[Any, Any]") -> Callable[[Any], bool]:
    """A termination/trigger predicate over the raw event: true when ``p`` completes. Reads the
    ``substrate.ProducerCompleted`` lifecycle event's ``producer.kind`` against ``p``'s derived
    kind, so no string is typed by the author."""

    def when(c: Any) -> bool:
        return (
            c.event is not None
            and getattr(c.event, "kind", "") == PRODUCER_COMPLETED
            and isinstance(getattr(c.event, "payload", None), dict)
            and c.event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
