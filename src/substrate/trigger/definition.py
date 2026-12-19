# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Trigger, the firing policies that decide when it fires, and the cooldowns between firings."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType

from msgspec import Struct

from ..encoding import canonical_bytes
from .context import Ctx
from ..event import Event
from ..event.kinds import recorded_kinds, sources_in
from ..predicate.definition import Predicate
from ..producer.definition import Producer
from ..utils import kebab

TriggerId = NewType("TriggerId", str)


def always(_c):  # type: ignore[no-untyped-def]
    return True


class Logical(Struct, frozen=True):
    appends: int = 0


class WallClock(Struct, frozen=True):
    seconds: float = 1.0


Cooldown = Logical | WallClock


class Once(Struct, frozen=True):
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        if idx in fired:
            return False, None
        fired.add(idx)
        return True, None


class PerEvent:
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None


class PerKey(Struct, frozen=True):
    fn: Callable[[Event], Any]

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        key = self.fn(event)
        canonical = canonical_bytes(key)
        seen_keys = seen.get(idx)
        if seen_keys is None:
            seen_keys = set()
            seen[idx] = seen_keys
        if canonical in seen_keys:
            return False, None
        seen_keys.add(canonical)
        return True, key


class WhileTrue:
    def __init__(self, cooldown: Cooldown | None = None) -> None:
        self.cooldown = cooldown or Logical(0)

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None


FiringPolicy = Once | PerEvent | PerKey | WhileTrue


@dataclass(frozen=True)
class Trigger[E, In]:
    on: type[E] | tuple[type[Any], ...]
    start: Producer[In, Any]
    input: Callable[[Ctx[E]], In]
    when: Predicate[E] = always
    policy: FiringPolicy | None = None
    cooldown: Cooldown | None = None
    name: StrEnum | None = None
    namespace: str | None = None

    @property
    def event_types(self) -> tuple[type[Any], ...]:
        return sources_in(self.on)

    @property
    def kinds(self) -> frozenset[str]:
        return recorded_kinds(self.event_types)

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.event_types

    @property
    def id(self) -> TriggerId:
        if self.name is not None:
            base = self.name.value
        else:
            event = "-".join(kebab(event_type.__name__) for event_type in self.event_types)
            when_name = getattr(self.when, "__name__", "<lambda>")
            qualifier = "" if when_name in ("always", "<lambda>") else f"-{kebab(when_name)}"
            base = f"{self.start.kind}{qualifier}-on-{event}"
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")
