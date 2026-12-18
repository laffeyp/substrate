# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Read-only projections of a run record: graphs, provenance, divergence, narration, summary."""

from .divergence import (
    Divergence,
    FrameDiff,
    all_divergences,
    first_divergence,
    frame_sort_key,
)
from .graph import (
    ProducerInstance,
    ProducerNode,
    ProducerStatus,
    RouteEdge,
    RunGraph,
    TopologyGraph,
    TriggerEdge,
    run_graph,
    topology_graph,
)
from .narration import NarrationLine, NarrationSummary, narrate, narration_summary
from .provenance import decisions_between, explain_producer, trace_ancestry, view_at
from .summary import run_name, terminal_output

__all__ = [
    "Divergence",
    "FrameDiff",
    "NarrationLine",
    "NarrationSummary",
    "ProducerInstance",
    "ProducerNode",
    "ProducerStatus",
    "RouteEdge",
    "RunGraph",
    "TopologyGraph",
    "TriggerEdge",
    "all_divergences",
    "decisions_between",
    "explain_producer",
    "first_divergence",
    "frame_sort_key",
    "narrate",
    "narration_summary",
    "run_graph",
    "run_name",
    "terminal_output",
    "topology_graph",
    "trace_ancestry",
    "view_at",
]
