# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `producer/producer.py`, and the shapes the runtime drives a Producer through."""

from __future__ import annotations

from collections.abc import AsyncIterable, Callable
from typing import Any, Protocol, runtime_checkable

from ..event import Event
from .producer import Body as Body, Producer as Producer, ProducerKind as ProducerKind


@runtime_checkable
class ProducerShape[In](Protocol):
    def __call__(self, input: In) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape[Any]]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape[Any]: ...
