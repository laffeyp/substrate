# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`RunResult` and the ambient reads of the run a coroutine executes in."""

from __future__ import annotations

import contextvars
from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from .._support.kinds import RunStatus
from ..event import Event

if TYPE_CHECKING:
    from .execution import Runtime


class RunResult(Struct, frozen=True):
    run_id: str
    record_root: str
    status: RunStatus
    final_event: Event | None
    elapsed_seconds: float
    finalisation_payload: Any | None


CURRENT_RUNTIME: contextvars.ContextVar["Runtime | None"] = contextvars.ContextVar(
    "substrate.CURRENT_RUNTIME", default=None
)


def current_record_root() -> Path | None:
    runtime = CURRENT_RUNTIME.get()
    return runtime._record_root if runtime is not None else None
