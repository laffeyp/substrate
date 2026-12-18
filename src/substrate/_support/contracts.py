# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Structural protocols the user implements: the shapes of the two kernel primitives (ProducerShape,
ViewShape).

These are typing.Protocol so user code satisfies them by shape, not inheritance
(design spec §9.6: factory returns a callable; no class hierarchy required). Signatures
mirror technical spec §16. Producer and View are kernel primitives the runtime drives
directly.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from ..event import Event, Subscription
from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape

__all__ = [
    "EmbeddedShape",
    "ProducerFactory",
    "ProducerShape",
    "TriggerContext",
    "ViewShape",
]


@runtime_checkable
class ViewShape(Protocol):
    subscription: Subscription
    deterministic: bool

    def update(self, event: Event) -> None: ...
    def value(self) -> Any: ...


@dataclass(frozen=True)
class TriggerContext:
    event: Event
    views: Mapping[str, ViewShape]
    staged: Mapping[str, Any]
