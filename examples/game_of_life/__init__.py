# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Conway's Game of Life as a Topology."""

from .grid import Grid, blinker, glider
from .topology import CellNext, CellTick, GameOfLife, Generation

__all__ = ["CellNext", "CellTick", "GameOfLife", "Generation", "Grid", "blinker", "glider"]
