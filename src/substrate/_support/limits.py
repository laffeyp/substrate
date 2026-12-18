# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports each limit from its home; the two in `runtime.execution` load when read."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..encoding import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from ..record.framing import FRAME_MAX_BYTES
from ..record.live import POLL_INTERVAL_MS
from ..record.record_writer import SEGMENT_MAX_BYTES
from ..runtime.lifecycle_events import INITIAL_TRIGGER_ID
from ..runtime.payload_resolution import BLOB_THRESHOLD_BYTES

if TYPE_CHECKING:
    from ..runtime.execution import BUDGET_US, HYSTERESIS_K

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "BUDGET_US",
    "FRAME_MAX_BYTES",
    "HYSTERESIS_K",
    "INITIAL_TRIGGER_ID",
    "JSON_SAFE_INT_MAX",
    "JSON_SAFE_INT_MIN",
    "POLL_INTERVAL_MS",
    "SEGMENT_MAX_BYTES",
]


def __getattr__(name: str) -> int:
    if name not in ("BUDGET_US", "HYSTERESIS_K"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from ..runtime import execution

    value: int = getattr(execution, name)
    return value
