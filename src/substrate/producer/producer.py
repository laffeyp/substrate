# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer, the declaration of a computation, with its typed body and its Budget."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from functools import cached_property
from typing import NewType, Protocol

from msgspec import Struct

from ..utils import kebab

ProducerKind = NewType("ProducerKind", str)


class Cap(Struct, frozen=True):
    limit: int | float
    reason: str


class Budget(Struct, frozen=True):
    wall_seconds: Cap | None = None
    event_counts: dict[str, Cap] | None = None


class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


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

    @cached_property
    def kind(self) -> ProducerKind:
        if self.name is not None:
            base = self.name.value
        else:
            raw = getattr(self.body, "__name__", type(self.body).__name__)
            base = kebab(raw.lstrip("_"))
            if self.key is not None:
                base = f"{base}-{self.key}"
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")

    @cached_property
    def types_by_kind(self) -> Mapping[str, type[Out]]:
        return {event_type.__name__: event_type for event_type in self.emits}

    @property
    def export_map(self) -> dict[str, str] | None:
        return None

    def body_for_run(self) -> Body[In, Out]:
        return self.body if self.state is None else self.state()
