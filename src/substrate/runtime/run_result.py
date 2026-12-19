# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `topology/run_result.py` and `bus/phase.py`, deprecated."""

from ..bus.phase import RunPhase, RunStatus
from ..topology.run_result import CURRENT_RUNTIME, RunResult, current_record_root

__all__ = ["CURRENT_RUNTIME", "RunPhase", "RunResult", "RunStatus", "current_record_root"]
