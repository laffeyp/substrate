# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Recursive decomposition: a task is cut into subtasks until each is small enough to solve."""

from .topology import (
    DepthBudgetExceeded,
    RecursiveDecomposition,
    SolutionReached,
    SubtaskProposed,
)

__all__ = [
    "DepthBudgetExceeded",
    "RecursiveDecomposition",
    "SolutionReached",
    "SubtaskProposed",
]
