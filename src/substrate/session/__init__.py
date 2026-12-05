# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The session SERVICE: the top-level package that drives runs of the session topology.

Under Layout B the service sits above `substrate.topologies` in the layer order, so a service
file imports topology-side types downward. The session TOPOLOGY stays under
`substrate/topologies/session/`. Today this package holds `delegate.py`, `application_registry.py`,
`pair_coding_composite.py` and `templates/`; later sprints in the Layout B chain move registry,
bundles, naming, workspace, mcp_channel and runs/ into here.
"""

from __future__ import annotations

from .application_registry import (
    ApplicationRuns,
    ApplicationSpec,
    ManifestError,
    SlotKind,
    SlotSpec,
    load_manifests,
    spec_to_wire,
)
from .delegate import (
    SESSION_ENDED_MID_DELEGATE,
    DelegateArgs,
    make_delegate,
    prefix_context_slice,
)
from .pair_coding_composite import pair_coding_application
from .templates.interpolate import TemplateError, parse_template_header, render

__all__ = [
    "SESSION_ENDED_MID_DELEGATE",
    "ApplicationRuns",
    "ApplicationSpec",
    "DelegateArgs",
    "ManifestError",
    "SlotKind",
    "SlotSpec",
    "TemplateError",
    "load_manifests",
    "make_delegate",
    "pair_coding_application",
    "parse_template_header",
    "prefix_context_slice",
    "render",
    "spec_to_wire",
]
