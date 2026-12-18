# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer, the body it is declared from, and the shapes the runtime drives it through."""

from __future__ import annotations

from collections.abc import AsyncIterable, AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType, Protocol, TYPE_CHECKING, runtime_checkable

from ..event import Event
from ..utils import kebab

if TYPE_CHECKING:
    from ..topology.registration import Budget

ProducerKind = NewType("ProducerKind", str)


class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


class ContextBody[In, Out](Protocol):
    def __call__(self, input: In, run: Any, /) -> AsyncIterator[Out]: ...


@runtime_checkable
class ProducerShape[In](Protocol):
    def __call__(self, input: In) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape[Any]]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape[Any]: ...


@dataclass(frozen=True)
class Producer[In, Out]:
    body: Body[In, Out]
    emits: tuple[type[Out], ...]
    key: object = None
    deterministic: bool = False
    name: StrEnum | None = None
    namespace: str | None = None
    state: Callable[[], Body[In, Out]] | None = None
    budget: Budget | None = None
    author_version: str | None = None
    schema_version: int = 1

    @property
    def kind(self) -> ProducerKind:
        if self.name is not None:
            base = self.name.value
        else:
            raw = getattr(self.body, "__name__", type(self.body).__name__)
            base = kebab(raw.lstrip("_"))
            if self.key is not None:
                base = f"{base}-{self.key}"
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")
