# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The CI session topology with the calculator's tools: the suite the committed `session` and
`daily` records were written with."""

from __future__ import annotations

from typing import Any

from examples.tool_loop.calculator import CALCULATOR
from substrate.kernel.topology import Topology
from substrate.session.ci import ci_session_topology


def calculator_ci_session(**options: Any) -> Topology:
    return ci_session_topology(tools=CALCULATOR, **options)
