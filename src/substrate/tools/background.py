# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Background-task table: re-exports from `substrate.topologies.tool_loop.background`.

Expand-phase shim. The definitions still live under tool_loop; callers that migrate to
`substrate.tools.background` reach them via this module until the contract phase moves
the definitions here. See `src/substrate/tools/__init__.py` for the design citation.
"""

from __future__ import annotations

from ..topologies.tool_loop.background import (
    OUTPUT_CAP_BYTES,
    Task,
    TaskStatus,
    TaskTable,
    read_since,
)

__all__ = [
    "OUTPUT_CAP_BYTES",
    "Task",
    "TaskStatus",
    "TaskTable",
    "read_since",
]
