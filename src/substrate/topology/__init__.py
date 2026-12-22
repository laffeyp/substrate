# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Topology arranges producers, joins their routes, and runs them on one record."""

from ..producer.producer import Budget, Cap
from .join import Join
from .run_result import RunResult, current_record_root
from .runtime import RunOptions
from .topology import Initial, Topology
from .at_rest import append_input

__all__ = [
    "append_input",
    "Topology",
    "Initial",
    "Join",
    "RunOptions",
    "RunResult",
    "current_record_root",
    "Budget",
    "Cap",
]
