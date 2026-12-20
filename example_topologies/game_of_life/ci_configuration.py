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


def ci_mode_topology() -> GameOfLife:
    return GameOfLife(BLINKER, generations=2)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


def glider_topology() -> GameOfLife:
    return GameOfLife(GLIDER, generations=4)


async def glider(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await glider_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "glider": glider}
