# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The best-of-N loop: the Topology to include, its deprecated old name, and its events."""

from .contracts import Candidate, Draft, Exhausted, Solved, Verdict
from .topology import best_of_n_fragment, best_of_n_topology

__all__ = [
    "Candidate",
    "Draft",
    "Exhausted",
    "Solved",
    "Verdict",
    "best_of_n_fragment",
    "best_of_n_topology",
]
