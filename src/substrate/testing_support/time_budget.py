# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs a topology with no time budget and reads its record back with the default budget."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate.record.record_reader import read_record
from substrate.runtime.execution import BUDGET_US, Runtime

NO_BUDGET_US = 10**9


async def run_as_recorded(root: Path, topology: Callable[[], Any]) -> list[dict[str, Any]]:
    await Runtime(root, budget_us=NO_BUDGET_US).run(topology())
    envelopes = list(read_record(root))
    started = next(e for e in envelopes if e["kind"] == "substrate.RunStarted")
    started["payload"]["config"]["budget_us"] = BUDGET_US
    return envelopes
