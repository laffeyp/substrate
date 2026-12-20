# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run of k-means that has a committed record, and the folder of the record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.topology.runtime import RunOptions

from .topology import KMeans

RECORDS = Path(__file__).parent / "records"

POINTS = (
    (1.0, 1.0),
    (2.0, 1.0),
    (8.0, 8.0),
    (1.0, 2.0),
    (9.0, 8.0),
    (1.0, 8.0),
    (8.0, 9.0),
    (2.0, 9.0),
    (1.0, 9.0),
)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await KMeans(POINTS, cluster_count=3, rounds=10).run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
