# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Firing, one Trigger during one run: what it answers to each event it listens to."""

from __future__ import annotations

import time
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

from msgspec import UNSET, UnsetType

from ..event import Event
from ..event.lifecycle import InputBuildFailed, PredicateQuarantined
from ..producer.start import ProducerStart, prepare_start
from ..utils import describe_error
from .context import Ctx
from .trigger import Logical, Trigger

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..record.sidecar import DiagnosticSidecar
    from ..view.view import View


class Firing:
    def __init__(
        self,
        trigger: Trigger[Any, Any],
        record: RecordWriter,
        *,
        budget_us: int,
        hysteresis_k: int,
        diagnostics: DiagnosticSidecar | None = None,
    ) -> None:
        self._trigger = trigger
        self._record = record
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        self._diagnostics = diagnostics
        self._seen: set[bytes] = set()
        self._matches = 0
        self._last_fired_match: int | None = None
        self._over_budget_in_a_row = 0
        self._is_quarantined = False

    @property
    def kinds(self) -> frozenset[str]:
        return self._trigger.kinds

    @property
    def is_quarantined(self) -> bool:
        return self._is_quarantined

    def answer(
        self, event: Event, views: Mapping[str, View[Any]], staged: Mapping[str, Any]
    ) -> ProducerStart | InputBuildFailed | PredicateQuarantined | None:
        if self._is_quarantined:
            return None
        self._matches += 1
        trigger = self._trigger
        context: Ctx[Any] = Ctx(event, trigger.event_types[0], views, staged, trigger.namespace)
        started_at = time.perf_counter()
        try:
            holds = trigger.when(context)
        except Exception as exc:  # noqa: BLE001 — a Predicate that raises is quarantined and recorded
            return self._quarantine("exception", error=describe_error(exc))
        elapsed_us = (time.perf_counter() - started_at) * 1e6
        if elapsed_us > self._budget_us:
            self._count_over_budget(event.seq, elapsed_us)
            if self._over_budget_in_a_row >= self._hysteresis_k:
                return self._quarantine("budget", measured_us=elapsed_us)
        else:
            self._over_budget_in_a_row = 0
        if not holds:
            if self._diagnostics is not None:
                self._note_refusal(self._diagnostics, event.seq, elapsed_us)
            return None
        if self._is_cooling_down():
            return None
        return self._fire(event, context)

    def _count_over_budget(self, seq: int, elapsed_us: float) -> None:
        self._over_budget_in_a_row += 1
        if self._diagnostics is not None:
            self._diagnostics.budget_violation(
                seq=seq,
                predicate_id=self._trigger.id,
                measured_us=elapsed_us,
                count=self._over_budget_in_a_row,
            )

    def _note_refusal(self, diagnostics: DiagnosticSidecar, seq: int, elapsed_us: float) -> None:
        diagnostics.predicate_evaluated(
            seq=seq, predicate_id=self._trigger.id, result=False, elapsed_us=elapsed_us
        )

    def _is_cooling_down(self) -> bool:
        cooldown = self._trigger.effective_cooldown
        return (
            isinstance(cooldown, Logical)
            and self._last_fired_match is not None
            and self._matches - self._last_fired_match < cooldown.appends
        )

    def _fire(self, event: Event, context: Ctx[Any]) -> ProducerStart | InputBuildFailed | None:
        trigger = self._trigger
        firing_key: object = None
        try:
            is_admitted, firing_key = trigger.firing_policy.admit(event, self._seen)
            if not is_admitted:
                return None
            start = prepare_start(
                self._record,
                trigger.start.kind,
                trigger.input(context),
                trigger_id=trigger.id,
                firing_key=firing_key,
                parent=event.producer.instance if event.producer is not None else None,
            )
        except Exception as exc:  # noqa: BLE001 — a policy's key or an input that raises is recorded
            return InputBuildFailed(
                trigger_id=trigger.id, firing_key=firing_key, error=describe_error(exc)
            )
        self._last_fired_match = self._matches
        return start

    def _quarantine(
        self, reason: str, *, measured_us: float = 0.0, error: str | UnsetType = UNSET
    ) -> PredicateQuarantined:
        self._is_quarantined = True
        return PredicateQuarantined(
            predicate_id=self._trigger.id,
            trigger_id=self._trigger.id,
            reason=reason,
            measured_us=measured_us,
            k=self._hysteresis_k,
            error=error,
        )
