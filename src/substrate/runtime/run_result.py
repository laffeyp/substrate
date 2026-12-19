# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A run's status, phase and result, and the ambient reads of the run a coroutine is in."""

from __future__ import annotations

import asyncio
import contextvars
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol

from msgspec import Struct

from ..event import Event


class RunStatus(StrEnum):
    INCOMPLETE = "incomplete"
    PAUSED = "paused"
    FINALISED = "finalised"
    FAILED = "failed"


class RunPhase(StrEnum):
    RUNNING = "running"
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        return self in (RunPhase.FINALISED, RunPhase.FAILED)


class RunResult(Struct, frozen=True):
    run_id: str
    record_root: str
    status: RunStatus
    final_event: Event | None
    elapsed_seconds: float
    finalisation_payload: Any | None


class _CurrentRun(Protocol):
    @property
    def _record_root(self) -> Path: ...

    @property
    def loop(self) -> asyncio.AbstractEventLoop | None: ...

    def inject_event(self, event: object) -> None: ...


CURRENT_RUNTIME: contextvars.ContextVar[_CurrentRun | None] = contextvars.ContextVar(
    "substrate.CURRENT_RUNTIME", default=None
)


def current_record_root() -> Path | None:
    runtime = CURRENT_RUNTIME.get()
    return runtime._record_root if runtime is not None else None
