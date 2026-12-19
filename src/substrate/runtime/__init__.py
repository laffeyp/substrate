# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Deprecated forms and old paths of a run, kept for the modules that still import them."""

from .exceptions import RecordNotAtRestError
from .external_event import ExternalEvent, append_at_rest
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root

__all__ = [
    "CURRENT_RUNTIME",
    "ExternalEvent",
    "RecordNotAtRestError",
    "RunPhase",
    "RunResult",
    "RunStatus",
    "append_at_rest",
    "current_record_root",
]
