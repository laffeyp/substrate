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
from ..kernel.event import Event


# ── cooldowns ──────────────────────────────────────────────────────────────────
class Logical(Struct, frozen=True):
    """Cooldown counted in append cycles (deterministic, replayable)."""

    appends: int = 0


class WallClock(Struct, frozen=True):
    """Cooldown in seconds. Opt-in; flagged at registration; demotes replay to 3(b)."""

    seconds: float = 1.0


Cooldown = Logical | WallClock


# ── firing policies ──────────────────────────────────────────────────────────--
#
# A firing policy is a FROZEN DESCRIPTION — it carries configuration (PerKey's key
# function, WhileTrue's cooldown) and no run state, so one declaration runs many times.
# The per-run firing state lives on the Bus, keyed by the Trigger's index: a `fired` set
# (the Trigger indices whose Once has fired) and a `seen` map (Trigger index -> the
# canonical keys PerKey has admitted). `admit` reads and writes that state through the two
# containers the Bus passes, exactly as the cycle already keeps `trigger_match_count`
# per run. (Card 369 moved `Once._fired`/`PerKey._seen` off the objects and onto the Bus;
# card 372 moves the Bus's own per-run state home onto the Bus itself.)
#
# `admit(event, append_index, fired, seen, idx)` is one signature across the closed set:
# a Query-from-Modifier split would separate "does it fire?" from "record that it fired",
# but the decision and the record are one atomic step per the dedup contract (§10), so the
# single method both decides and writes — now to the Bus's containers, not to `self`.
class Once(Struct, frozen=True):
    """First satisfaction fires; further satisfactions ignored. Frozen: carries no run
    state. The Bus records which Trigger indices have fired in its per-run `fired` set."""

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
    """Each newly-satisfying event fires the Trigger once. Stateless by construction."""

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
    """One firing per distinct key extracted from the event (CEP window-and-key). Frozen:
    the key function `fn` is configuration; the dedup state lives on the Bus.

    N-MEM-1 (memory bound — documented behavior, v1.0): the Bus's per-run `seen[idx]` set
    grows by one canonical-key entry per DISTINCT key the Trigger ever fires on, for the
    lifetime of the run. It is NOT evicted. For a bounded-key topology (e.g. PerKey over a
    fixed set of categories) this is O(distinct keys) and fine. For an UNBOUNDED-key,
    long-running topology (e.g. PerKey over a per-message id that never repeats) `seen[idx]`
    grows without bound — the dedup set is the cost of the "fire exactly once per key,
    forever" guarantee. v1.0 does NOT bound it: a windowed / LRU eviction would silently let
    an evicted key RE-FIRE (a dedup-correctness change, not a free optimization), so it needs
    a decision (a key-window/TTL on PerKey) rather than a quiet cap. The operational guidance
    for v1.0: do not key PerKey on an unbounded-cardinality field in a long-lived run; use
    PerEvent (no dedup state) or a bounded key. (Route `staged` is bounded by construction —
    keyed by the static set of declared Route slots, latest-wins per slot — so it is NOT part
    of this growth; only `seen` is.)"""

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
        canonical = canonical_bytes(key)  # implementation-stable dedup (§10)
        seen_keys = seen.get(idx)
        if seen_keys is None:
            seen_keys = set()
            seen[idx] = seen_keys
        if canonical in seen_keys:
            return False, None
        seen_keys.add(canonical)
        return True, key


class WhileTrue:
    """Fires continuously while the predicate holds, throttled by a cooldown.

    The cooldown is a TRIGGER-level concept (kernel §6 — "throttled by a cooldown"):
    cooldown enforcement lives in the runtime, which owns the single, replayable
    append-counter (subscription-matched cycles) and the wall-clock clock + replay-ceiling
    demotion. WhileTrue therefore does NOT self-throttle (that would double-enforce);
    `cooldown` is exposed so Topology.to_registration can lift it to the trigger level.
    `cooldown` is configuration, not run state — it is set once and never mutated."""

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
        # The predicate already gated this call; firing is admitted. The cooldown is
        # applied by the runtime (a single enforcement point), not here.
        return True, None


# CLOSED kernel set (review #23): firing policies — and Cooldowns above — are kernel-defined
# semantics, NOT an open extension point. A topology author SELECTS one of these; they cannot add
# a custom firing policy (the union is closed; mypy rejects anything outside it). This is by design
# (firing semantics are part of the replay contract) and is stated here so an author doesn't try —
# unlike Views and TerminationPolicies, which ARE open (constructible Protocols / callbacks).
FiringPolicy = Once | PerEvent | PerKey | WhileTrue


# ─────────────────────────────────────────────────────────────────────────────
# Ctx and Trigger (merged from declaration.py, r4:910). Ctx wraps the raw TriggerContext
# so a predicate/input written against Ctx[E] gets a typed event payload and typed View reads.
# ─────────────────────────────────────────────────────────────────────────────

from typing import TYPE_CHECKING, overload  # noqa: E402

import msgspec  # noqa: E402

from .constants import TriggerId, _always, _kebab  # noqa: E402
from .event import ProducerRef  # noqa: E402

if TYPE_CHECKING:
    from .route import Slot
    from .view import View


class Ctx[E]:
    """What a Trigger's ``when`` predicate and ``input`` mapping receive. ``c.event`` is the
    typed payload of the event that fired the Trigger (decoded to the Trigger's event type);
    ``c.seq`` and ``c.producer`` are the envelope's fields; ``c[view]`` reads a View's typed
    value and ``c[slot]`` a Route slot's ``S | None``."""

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


# Trigger uses Producer (from kernel.producer) in its `start` field; import at bottom to keep
# kernel.producer's module-load order simple (producer imports kernel.topology.Budget; topology
# imports Trigger — the cycle resolves via this bottom-of-module import).
from enum import StrEnum  # noqa: E402

from .producer import Producer  # noqa: E402


from dataclasses import dataclass as _dataclass  # noqa: E402

# Predicate[E] is the shape of a Trigger's `when` callback — Ctx[E] in, bool out.
from .predicate import Predicate as Predicate  # noqa: E402  (re-export; canonical home is kernel/predicate.py per r4:909)


@_dataclass(frozen=True)
class Trigger[E, In]:
    """When an event of kind ``on`` is appended and ``when`` holds over the Views, start ``start``
    with the input ``input`` builds. The id on the wire derives as ``<what-it-starts>-on-<event>``
    unless ``name`` pins it. ``on`` may be several kinds (``E`` their union). A fresh policy is
    minted per run so the declaration holds no run state."""

    on: type[E] | tuple[type[Any], ...]
    start: Producer[In, Any]
    input: Callable[[Ctx[E]], In]
    when: Predicate[E] = _always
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
            event = "-".join(_kebab(k.__name__) for k in self._on_kinds)
            when_name = getattr(self.when, "__name__", "<lambda>")
            qualifier = "" if when_name in ("_always", "<lambda>") else f"-{_kebab(when_name)}"
            base = f"{self.start.kind}{qualifier}-on-{event}"
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")
