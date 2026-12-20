# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Patches a run for tests: cancel a new Producer at once, or hold a resumed run's start."""

from __future__ import annotations

import time
from collections.abc import Callable

import pytest

from substrate.producer.start import ProducerStart
from substrate.producer.supervisor import ProducerSupervisor
from substrate.topology.run_start import restore_run


def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    kinds: set[str] = set()
    start_producer = ProducerSupervisor.start

    def start_then_cancel(self: ProducerSupervisor, start: ProducerStart) -> None:
        start_producer(self, start)
        if start.producer.kind in kinds:
            self.cancel_producer(
                start.producer.instance, cause="external", caller="test:bootstrap-esc"
            )

    monkeypatch.setattr(ProducerSupervisor, "start", start_then_cancel)
    return kinds


def _delayed[**P, R](function: Callable[P, R], seconds: float) -> Callable[P, R]:
    def call_later(*positional: P.args, **named: P.kwargs) -> R:
        time.sleep(seconds)
        return function(*positional, **named)

    return call_later


def hold_resumed_run_start(monkeypatch: pytest.MonkeyPatch, seconds: float) -> None:
    held = _delayed(restore_run, seconds)
    monkeypatch.setattr("substrate.topology.runtime.restore_run", held)
