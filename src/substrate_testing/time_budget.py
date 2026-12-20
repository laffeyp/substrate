# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs a topology with no time budget and reads its record back with the default budget."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from substrate.event.kinds import RUN_STARTED
from substrate.record.record_reader import read_record
from substrate.topology.runtime import BUDGET_US
from substrate.topology.topology import Topology

NO_BUDGET_US = 10**9


async def run_as_recorded(root: Path, topology: Callable[[], Topology]) -> list[dict[str, Any]]:
    await topology().run(root, budget_us=NO_BUDGET_US)
    envelopes = list(read_record(root))
    started = next(envelope for envelope in envelopes if envelope["kind"] == RUN_STARTED)
    started["payload"]["config"]["budget_us"] = BUDGET_US
    return envelopes
