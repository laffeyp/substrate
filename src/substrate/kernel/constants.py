# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Named constants.

Defaults are the technical spec §19 table; all are configurable at `Runtime(...)`
construction.
"""

from __future__ import annotations

SEGMENT_MAX_BYTES = 64 * 1024 * 1024
FRAME_MAX_BYTES = 1 * 1024 * 1024
BLOB_THRESHOLD_BYTES = 64 * 1024
ADMISSION_BOUND = 1024
FSYNC_INTERVAL_MS = 100
BUDGET_US = 100
HYSTERESIS_K = 3
POLL_INTERVAL_MS = 100
SIDECAR_FLUSH_MS = 500
WRITER_STATS_INTERVAL_MS = 1000

JSON_SAFE_INT_MAX = 2**53 - 1
JSON_SAFE_INT_MIN = -(2**53 - 1)

INITIAL_TRIGGER_ID = "__initial__"
