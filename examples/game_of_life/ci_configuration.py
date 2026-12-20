# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The runs of the Game of Life that have a committed record, and the folder of the records."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.topology.runtime import RunOptions

from .grid import BLINKER, GLIDER
from .topology import GameOfLife

RECORDS = Path(__file__).parent / "records"


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await GameOfLife(BLINKER, generations=2).run(record_root, **options)


async def glider(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await GameOfLife(GLIDER, generations=4).run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "glider": glider}
