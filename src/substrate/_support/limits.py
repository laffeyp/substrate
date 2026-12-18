# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Named constants.

Defaults are the technical spec §19 table; all are configurable at `Runtime(...)`
construction.
"""

from __future__ import annotations

from ..encoding import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from ..record.framing import FRAME_MAX_BYTES
from ..record.live import POLL_INTERVAL_MS
from ..record.record_writer import SEGMENT_MAX_BYTES
from ..runtime.lifecycle_events import INITIAL_TRIGGER_ID
from ..runtime.payload_resolution import BLOB_THRESHOLD_BYTES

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

BUDGET_US = 100
HYSTERESIS_K = 3
