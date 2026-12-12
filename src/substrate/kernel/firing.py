# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Firing: append-cycle step 5, evaluating Predicates and firing Triggers (technical §6.2, §10)."""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any

from ulid import ULID

from .kinds import INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, TRIGGER_FIRED
from .envelope import Event
from .errors import describe_error
from .producer_input import producer_input
from .protocols import TriggerContext
from .subscription_index import SubscriptionIndex
from .trigger import Logical

if TYPE_CHECKING:
    from .log.record_writer import RecordWriter
    from .log.sidecar import DiagnosticSidecar
    from .registration import TriggerReg


class Firing:
    """Owns the per-run firing state and evaluates the Triggers an appended event matches.

    The predicate quarantine set and per-trigger budget-violation counters, the trigger
    cooldown match counters, and the per-run firing-policy state (`fired`, `seen`)."""

    def __init__(
        self,
        triggers: Sequence[TriggerReg],
        trigger_index: SubscriptionIndex,
        record: RecordWriter,
        *,
        budget_us: int,
        hysteresis_k: int,
        diagnostics: DiagnosticSidecar | None,
        append_control: Callable[[str, dict[str, Any]], None],
        schedule: Callable[[tuple[str, Any, str, str | None]], None],
    ) -> None:
        self._triggers = triggers
        self._trigger_index = trigger_index
        self._record = record
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        # Off-bus diagnostic sink (§3.8). None when disabled — and when None its feed is
        # NEVER called, so the bus log is bit-identical with diagnostics on or off
        # (conformance check 14). It is fed AFTER the predicate decision, buffered, and
        # never touches the appended frame's bytes.
        self._diagnostics = diagnostics
        self._append_control = append_control
        self._schedule = schedule
        # Bookkeeping: the predicate quarantine set and per-trigger budget-violation counters,
        # the trigger cooldown match counters.
        self._quarantined: set[int] = set()
        self._predicate_violations: dict[int, int] = {}
        self._trigger_match_count: dict[int, int] = {}
        self._trigger_last_fired_match: dict[int, int] = {}
        # Per-run firing-policy state, keyed by Trigger index (moved off
        # Once._fired / PerKey._seen so a firing policy is a frozen, reusable description).
        # `fired` holds the Trigger indices whose Once has fired; `seen[index]` holds the
        # canonical keys PerKey has admitted for that Trigger. Fresh per run and per resume.
        self._fired: set[int] = set()
        self._seen: dict[int, set[bytes]] = {}

    @property
    def quarantined_count(self) -> int:
        return len(self._quarantined)

    def evaluate(self, event: Event, context: TriggerContext) -> None:
        triggers = self._triggers
        for index in self._trigger_index.select(event):
            if index in self._quarantined:
                continue
            trigger = triggers[index]
            # This append matches the trigger's subscription — count it for the logical
            # cooldown (kernel §6: cooldown is measured in subscription-matching appends).
            self._trigger_match_count[index] = self._trigger_match_count.get(index, 0) + 1
            started_at = time.perf_counter()
            try:
                fired = trigger.predicate(context)
            except Exception as exception:  # noqa: BLE001 — design §6.3: predicate raises -> immediate quarantine
                self._quarantine(
                    index, trigger.id, reason="exception", error=describe_error(exception)
                )
                continue
            elapsed_us = (time.perf_counter() - started_at) * 1e6
            if elapsed_us > self._budget_us:
                self._predicate_violations[index] = self._predicate_violations.get(index, 0) + 1
                if self._diagnostics is not None:  # off-bus, post-decision; never on a disabled run
                    self._diagnostics.budget_violation(
                        seq=event.seq,
                        predicate_id=trigger.id,
                        measured_us=elapsed_us,
                        count=self._predicate_violations[index],
                    )
                if self._predicate_violations[index] >= self._hysteresis_k:
                    self._quarantine(index, trigger.id, reason="budget", measured_us=elapsed_us)
                    continue
            else:
                self._predicate_violations[index] = 0
            if not fired:
                if self._diagnostics is not None:  # record the non-firing evaluation (§3.8)
                    self._diagnostics.predicate_evaluated(
                        seq=event.seq,
                        predicate_id=trigger.id,
                        result=False,
                        elapsed_us=elapsed_us,
                    )
                continue
            # Trigger-level logical cooldown (kernel §6 / technical §10): suppress a firing
            # within `appends` subscription-matching cycles of this trigger's last firing.
            # CHECKED BEFORE policy.admit so a cooldown-suppressed cycle does NOT consume the
            # policy's firing state — e.g. PerKey.admit mutates its seen-set, and a later
            # cooldown `continue` would permanently consume a key that never fired (silent
            # data loss). Logical cooldowns are append-counted and fully replayable;
            # wall-clock cooldowns are handled at registration (replay-ceiling demotion) —
            # pending-timer enforcement is deferred (see BLACKBOARD ## Deferred).
            cooldown = trigger.cooldown
            if isinstance(cooldown, Logical) and cooldown.appends > 0:
                last = self._trigger_last_fired_match.get(index)
                if last is not None and self._trigger_match_count[index] - last < cooldown.appends:
                    continue
            # The firing-policy admit (PerKey canonical-encodes the key for dedup) can raise
            # on a non-canonical key; treat that as an input-build failure rather than
            # crashing the writer (technical §10, §6.3).
            try:
                do_fire, firing_key = trigger.policy.admit(
                    event, event.seq, self._fired, self._seen, index
                )
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    INPUT_BUILD_FAILED,
                    {
                        "trigger_id": trigger.id,
                        "firing_key": None,
                        "error": describe_error(exception),
                    },
                )
                continue
            if not do_fire:
                continue
            # Build → canonicalize → copy the resolved input, ALL inside one guard: a
            # non-canonical builder output is an InputBuildFailed (no Producer starts), never
            # an uncaught crash (technical §6.2 step 5 / §6.3 / F-TRIG-5). K267: the recorded
            # input, its hash and the Producer's copy come from one canonical byte string.
            try:
                resolved = trigger.input_builder(context)
                input_fields, input_hash, input_copy = producer_input(self._record, resolved)
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    INPUT_BUILD_FAILED,
                    {
                        "trigger_id": trigger.id,
                        "firing_key": firing_key,
                        "error": describe_error(exception),
                    },
                )
                continue
            instance = str(ULID())
            parent = event.producer.instance if event.producer else None
            self._append_control(
                TRIGGER_FIRED,
                {
                    "trigger_id": trigger.id,
                    "firing_key": firing_key,
                    "factory": trigger.starts,
                    "instance": instance,  # the spawned Producer instance — F-OBS-2
                    **input_fields,
                    "input_sha256": input_hash,
                },
            )
            self._schedule((trigger.starts, input_copy, instance, parent))
            self._trigger_last_fired_match[index] = self._trigger_match_count[index]

    def _quarantine(
        self,
        index: int,
        trigger_id: str,
        *,
        reason: str,
        measured_us: float = 0.0,
        error: str | None = None,
    ) -> None:
        self._quarantined.add(index)
        self._predicate_violations[index] = 0
        payload: dict[str, Any] = {
            "predicate_id": trigger_id,
            "trigger_id": trigger_id,
            "reason": reason,
            "measured_us": measured_us,
            "k": self._hysteresis_k,
        }
        if error is not None:
            payload["error"] = error
        self._append_control(PREDICATE_QUARANTINED, payload)
