# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The session SERVICE: the top-level package that drives runs of the session topology.

Under Layout B the service sits above `substrate.topologies` in the layer order, so a service
file imports topology-side types downward. The session TOPOLOGY stays under
`substrate/topologies/session/`. Today this package holds `delegate.py` only; later sprints in
the Layout B chain move registry, bundles, naming, templates, workspace, mcp_channel,
application_registry, pair_coding_composite, and runs/ into here.
"""

from __future__ import annotations

from .delegate import (
    SESSION_ENDED_MID_DELEGATE,
    DelegateArgs,
    make_delegate,
    prefix_context_slice,
)

__all__ = [
    "SESSION_ENDED_MID_DELEGATE",
    "DelegateArgs",
    "make_delegate",
    "prefix_context_slice",
]
