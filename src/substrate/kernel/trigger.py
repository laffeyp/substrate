# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Firing policies and cooldowns (kernel §6; technical §10).

A firing policy decides, given a satisfying event, whether the Trigger fires now and
under what `firing_key`. PerKey extraction is canonically encoded before dedup so
behavior is implementation-stable (technical §10). Cooldowns are logical by default
(append-counted); wall-clock is opt-in and demotes the replay ceiling to 3(b).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from msgspec import Struct

from .encoding import canonical_bytes
from ..kernel.envelope import Event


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


from typing import TYPE_CHECKING, overload  # noqa: E402

import msgspec  # noqa: E402

from .names import TriggerId, always, kebab  # noqa: E402
from .envelope import ProducerRef  # noqa: E402

if TYPE_CHECKING:
    from .route import Slot
    from .view import View


class Ctx[E]:
    def __init__(self, raw: Any, on: type[E]) -> None:
        self._raw = raw
        self._on = on

    @property
    def event(self) -> E:
        return msgspec.convert(self._raw.event.payload, self._on)

    @property
    def seq(self) -> int:
        return int(self._raw.event.seq)

    @property
    def producer(self) -> ProducerRef | None:
        p = self._raw.event.producer
        return p if p is None else p

    @overload
    def __getitem__[T](self, key: "View[T]") -> T: ...
    @overload
    def __getitem__[S](self, key: "Slot[S]") -> S | None: ...
    def __getitem__(self, key: Any) -> Any:
        from .route import Slot

        if isinstance(key, Slot):
            raw = self._raw.staged.get(key.wire_name)
            return None if raw is None else key.decode(raw)
        return key.decode(self._raw.views[key.wire_name].value())


from enum import StrEnum  # noqa: E402

from .producer import Producer  # noqa: E402


from dataclasses import dataclass as _dataclass  # noqa: E402

type Predicate[E] = Callable[[Ctx[E]], bool]


@_dataclass(frozen=True)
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
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def id(self) -> TriggerId:
        if self.name is not None:
            base = self.name.value
        else:
            event = "-".join(kebab(k.__name__) for k in self._on_kinds)
            when_name = getattr(self.when, "__name__", "<lambda>")
            qualifier = "" if when_name in ("always", "<lambda>") else f"-{kebab(when_name)}"
            base = f"{self.start.kind}{qualifier}-on-{event}"
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")
