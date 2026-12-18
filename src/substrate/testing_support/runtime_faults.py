# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Patches the Runtime for tests: cancel a new Producer at once, or hold a resumed run's start."""

from __future__ import annotations

import time
from typing import Any

import pytest

from substrate.runtime.execution import Runtime


def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    kinds: set[str] = set()
    flush = Runtime._flush_scheduled

    def flush_then_cancel(self: Runtime) -> None:
        before = set(self.live_instances())
        flush(self)
        for inst in set(self.live_instances()) - before:
            if self.live_instances().get(inst) in kinds:
                self.cancel_producer(inst, cause="external", caller="test:bootstrap-esc")

    monkeypatch.setattr(Runtime, "_flush_scheduled", flush_then_cancel)
    return kinds


def hold_resumed_run_start(monkeypatch: pytest.MonkeyPatch, seconds: float) -> None:
    bootstrap = Runtime._resume_bootstrap

    def held(self: Runtime, registration: Any, resume_event: Any) -> None:
        time.sleep(seconds)
        bootstrap(self, registration, resume_event)

    monkeypatch.setattr(Runtime, "_resume_bootstrap", held)
