# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Firing: evaluates the matching Triggers' Predicates and schedules the Producers they start."""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any

from msgspec import UNSET, UnsetType
from ulid import ULID

from ..event import Event
from ..event.lifecycle import (
    InputBuildFailed,
    LifecycleEvent,
    PredicateQuarantined,
    TriggerFired,
)
from ..trigger import Ctx, Logical
from ..utils import describe_error
from .producer_input import producer_input
from .subscription_index import SubscriptionIndex

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..record.sidecar import DiagnosticSidecar
    from ..topology.registration import TriggerReg
    from ..view.definition import ViewShape


# NOTE: I think this is another example of the confusion of core concepts here in the codebase.
# Firing is a property of the Trigger itself, right? Too much of the core concept space has been
# spread into the Runtime - this is part of the Topology. The Topology is an object that can be run.
# The runtime contains the mechanisms for making it run.
#
# BUT: Do we even need the notion of Runtime? why can't the topology run itself, or... why is every
# topology that is written and a valid topology not an executable program in its own right. Ie,
# Topology.run(), not Runtime.run(Topology) - Is this the missing piece we need to collapse the idea
# correctly into actual code?
class Firing:
    def __init__(
        self,
        triggers: Sequence[TriggerReg],
        trigger_index: SubscriptionIndex,
        record: RecordWriter,
        *,
        budget_us: int,
        hysteresis_k: int,
        diagnostics: DiagnosticSidecar | None,
        append_control: Callable[[LifecycleEvent], None],
        schedule: Callable[[tuple[str, Any, str, str | None]], None],
    ) -> None:
        self._triggers = triggers
        self._trigger_index = trigger_index
        self._record = record
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        self._diagnostics = diagnostics
        self._append_control = append_control
        self._schedule = schedule
        self._quarantined: set[int] = set()
        self._predicate_violations: dict[int, int] = {}
        self._trigger_match_count: dict[int, int] = {}
        self._trigger_last_fired_match: dict[int, int] = {}
        self._fired: set[int] = set()
        self._seen: dict[int, set[bytes]] = {}

    @property
    def quarantined_count(self) -> int:
        return len(self._quarantined)

    def evaluate(
        self,
        event: Event,
        views: Mapping[str, ViewShape],
        staged: Mapping[str, Any],
    ) -> None:
        triggers = self._triggers
        for index in self._trigger_index.select(event):
            if index in self._quarantined:
                continue
            trigger = triggers[index]
            self._trigger_match_count[index] = self._trigger_match_count.get(index, 0) + 1
            context: Ctx[Any] = Ctx(event, trigger.on, views, staged)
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
                if self._diagnostics is not None:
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
                if self._diagnostics is not None:
                    self._diagnostics.predicate_evaluated(
                        seq=event.seq,
                        predicate_id=trigger.id,
                        result=False,
                        elapsed_us=elapsed_us,
                    )
                continue
            cooldown = trigger.cooldown
            if isinstance(cooldown, Logical) and cooldown.appends > 0:
                last = self._trigger_last_fired_match.get(index)
                if last is not None and self._trigger_match_count[index] - last < cooldown.appends:
                    continue
            try:
                do_fire, firing_key = trigger.policy.admit(
                    event, event.seq, self._fired, self._seen, index
                )
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    InputBuildFailed(
                        trigger_id=trigger.id,
                        firing_key=None,
                        error=describe_error(exception),
                    )
                )
                continue
            if not do_fire:
                continue
            try:
                started_with = producer_input(self._record, trigger.input_builder(context))
            except Exception as exception:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self._append_control(
                    InputBuildFailed(
                        trigger_id=trigger.id,
                        firing_key=firing_key,
                        error=describe_error(exception),
                    )
                )
                continue
            instance = str(ULID())
            parent = event.producer.instance if event.producer else None
            self._append_control(
                TriggerFired(
                    trigger_id=trigger.id,
                    firing_key=firing_key,
                    factory=trigger.starts,
                    instance=instance,
                    input_sha256=started_with.sha256,
                    resolved_input=started_with.resolved_input,
                    input_blob=started_with.input_blob,
                )
            )
            self._schedule((trigger.starts, started_with.copy, instance, parent))
            self._trigger_last_fired_match[index] = self._trigger_match_count[index]

    def _quarantine(
        self,
        index: int,
        trigger_id: str,
        *,
        reason: str,
        measured_us: float = 0.0,
        error: str | UnsetType = UNSET,
    ) -> None:
        self._quarantined.add(index)
        self._predicate_violations[index] = 0
        self._append_control(
            PredicateQuarantined(
                predicate_id=trigger_id,
                trigger_id=trigger_id,
                reason=reason,
                measured_us=measured_us,
                k=self._hysteresis_k,
                error=error,
            )
        )
