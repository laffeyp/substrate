# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Top-level record surface (r4:927).

`Record` is the typed read model — the single read handle a caller holds for an open or
closed run. The inspection queries that previously lived in `substrate.projections`
(graph, inspect, narrate) are re-exported here, and each is bound to `Record` as a
method so `record.topology_graph()`, `record.narrate()`, `record.explain_producer(...)`
all work; the module-level functions keep working for callers that already pass a
`Record` or a path as the first argument.

The writer stays in `substrate.kernel.log` (r4:927, "writer stays in kernel as
kernel/log/"). The reader is here.
"""

from __future__ import annotations

from .kernel.log.live import attach  # noqa: F401
from .kernel.log.read_model import Explanation, Record  # noqa: F401
from .record_graph import (  # noqa: F401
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
from .record_inspect import (  # noqa: F401
    Divergence,
    FrameDiff,
    all_divergences,
    decisions_between,
    explain_producer,
    first_divergence,
    frame_sort_key,
    load_name_map,
    trace_ancestry,
    view_at,
)
from .record_narrate import (  # noqa: F401
    NarrationLine,
    NarrationSummary,
    narrate,
    narration_summary,
)

# Bind the inspection queries to `Record` as methods. Each function already accepts a
# `Record | Path | str | Iterable[dict]` as its first argument, so `record.method(...)`
# binds `self` as that first argument and keeps the module-level call shape too.
Record.topology_graph = topology_graph  # type: ignore[attr-defined]
Record.run_graph = run_graph  # type: ignore[attr-defined]
Record.narrate = narrate  # type: ignore[attr-defined]
Record.narration_summary = narration_summary  # type: ignore[attr-defined]
Record.explain_producer = explain_producer  # type: ignore[attr-defined]
Record.trace_ancestry = trace_ancestry  # type: ignore[attr-defined]
Record.view_at = view_at  # type: ignore[attr-defined]
Record.decisions_between = decisions_between  # type: ignore[attr-defined]
