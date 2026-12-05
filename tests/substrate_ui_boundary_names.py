# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The substrate names substrate-ui's import boundary depends on.

Each pair is `(path, name)`: substrate-ui's `substrate_boundary.py` does
`from <path> import <name>`. The 104 pairs below were copied once, by hand,
from that module's import statements (substrate-ui card 540) — 104 names across
31 substrate paths. This is a consumer-driven contract fixture: substrate owns
the list and the check (`test_substrate_ui_boundary_contract.py`), so a substrate
rename that would break substrate-ui fails substrate's own gate first.

The list is committed data. The contract test reads it; it does NOT import
across the repo boundary into substrate-ui at run time. When substrate-ui's
boundary surface changes, this file is re-derived from `substrate_boundary.py`
by hand and the count re-asserted.

The one aliased import — `from substrate import session as session_pkg`
— is recorded under its real substrate name, `session`, not the local alias:
the contract protects the attribute substrate actually exposes.
"""

from __future__ import annotations

# (substrate path, imported name). 104 pairs, 31 paths. Order follows
# substrate_boundary.py's import statements.
BOUNDARY_NAMES: list[tuple[str, str]] = [
    ("substrate", "api"),
    ("substrate.models", "CliResponder"),
    ("substrate.models", "DeterministicResponder"),
    ("substrate.models", "DriverParamKey"),
    ("substrate.models.harness_streams", "SUBSTRATE_MCP_SERVER"),
    ("substrate.models.models", "OllamaResponder"),
    ("substrate.models.models", "ollama_base_url"),
    ("substrate.api", "PerEvent"),
    ("substrate.api", "Runtime"),
    ("substrate.api", "Subscription"),
    ("substrate.api", "any_of"),
    ("substrate.api", "pause_await_input"),
    ("substrate.api", "quiescence"),
    ("substrate.api", "read_record"),
    ("substrate.api", "threshold_count"),
    ("substrate.app", "FreshSessionRequiresUserMessage"),
    ("substrate.app", "NameCollision"),
    ("substrate.app", "SessionEndedMidTurn"),
    ("substrate.app", "SessionManifest"),
    ("substrate.app", "SessionRegistry"),
    ("substrate.app", "SessionStatus"),
    ("substrate.app", "TornRecordOnResume"),
    ("substrate.app", "build"),
    ("substrate.app", "daemon_client"),
    ("substrate.app", "language_catalog"),
    ("substrate.app", "language_drift"),
    ("substrate.app", "language_view"),
    ("substrate.app", "release_python_home"),
    ("substrate.app", "review"),
    ("substrate.app", "run_hold"),
    ("substrate.app", "workspace"),
    ("substrate.assay.cells", "read_meta"),
    ("substrate.assay.cells", "read_rows"),
    ("substrate.assay.cells", "report_from_cells"),
    ("substrate.kernel.constants", "PRODUCER_CANCELLED"),
    ("substrate.kernel.constants", "PRODUCER_STARTED"),
    ("substrate.kernel.errors", "RecordGapError"),
    ("substrate.testing", "assert_event"),
    ("substrate.testing", "assert_no_event"),
    ("substrate.topologies", "bundled"),
    ("substrate", "session"),
    ("substrate.session", "registry"),
    ("substrate.topologies.applications.best_of_n_verified", "best_of_n_verified_topology"),
    ("substrate.topologies.applications.fanout_review", "fanout_review_topology"),
    ("substrate.session.pair_coding_composite", "pair_coding_application"),
    ("substrate.session.application_registry", "load_manifests"),
    ("substrate.session.application_registry", "spec_to_wire"),
    ("substrate.topologies.applications.research_sweep", "research_sweep_topology"),
    ("substrate.topologies.code_review", "DEFAULT_ROLES"),
    ("substrate.session.run", "RunSpec"),
    ("substrate.session", "FileWritten"),
    ("substrate.session", "FinalAnswer"),
    ("substrate.session", "ModelReply"),
    ("substrate.session", "Park"),
    ("substrate.session", "Returned"),
    ("substrate.session", "SessionEndRequested"),
    ("substrate.session", "SessionWarning"),
    ("substrate.session", "ToolCall"),
    ("substrate.session", "ToolResult"),
    ("substrate.session", "TopologyRunStarted"),
    ("substrate.session", "UserMessage"),
    ("substrate.session", "session_topology"),
    ("substrate.session.environment", "session_baseline"),
    ("substrate.session.model_class", "GuidanceLevel"),
    ("substrate.session.model_class", "LEVEL_BUNDLES"),
    ("substrate.session.model_class", "class_variant"),
    ("substrate.session.model_class", "classify"),
    ("substrate.session.model_class", "guidance_bundle"),
    ("substrate.session.model_class", "guidance_level"),
    ("substrate.session.roles", "resolve_role_prompt"),
    ("substrate.session.skills", "make_skill_tool"),
    ("substrate.session.transcript", "DriverContextCache"),
    ("substrate.session.transcript", "resolve_driver_context"),
    ("substrate.session.vocabulary", "Attachment"),
    ("substrate.session.vocabulary", "Control"),
    ("substrate.session.vocabulary", "HANDOFF_DEFAULT"),
    ("substrate.session.vocabulary", "HandoffPosition"),
    ("substrate.session.vocabulary", "LANGUAGE_INTENTS"),
    ("substrate.session.vocabulary", "LEGACY_SESSION_KINDS"),
    ("substrate.session.vocabulary", "LENGTH_DEFAULT"),
    ("substrate.session.vocabulary", "LengthPosition"),
    ("substrate.session.vocabulary", "TONE_DEFAULT"),
    ("substrate.session.vocabulary", "TURN_END_KINDS"),
    ("substrate.session.vocabulary", "TonePosition"),
    ("substrate.session.registry", "PENDING_INTERRUPT"),
    ("substrate.session.registry", "SessionBusy"),
    ("substrate.session.registry", "_record_state"),
    ("substrate.session.registry", "_scan_record_status"),
    ("substrate.topologies.tool_loop", "INJECTED_EVENT_KINDS"),
    ("substrate.topologies.tool_loop", "tool_loop_topology"),
    ("substrate.topologies.tool_loop.background", "TaskStatus"),
    ("substrate.session.delegate", "SESSION_ENDED_MID_DELEGATE"),
    ("substrate.session.delegate", "make_delegate"),
    ("substrate.session.delegate", "prefix_context_slice"),
    ("substrate.topologies.tool_loop.substrate_tools", "make_inspect_record"),
    ("substrate.topologies.tool_loop.substrate_tools", "make_list_applications"),
    ("substrate.topologies.tool_loop.substrate_tools", "make_list_records"),
    ("substrate.topologies.tool_loop.substrate_tools", "make_list_sessions"),
    ("substrate.topologies.tool_loop.substrate_tools", "make_list_topologies"),
    ("substrate.topologies.tool_loop.substrate_tools", "make_run_topology"),
    ("substrate.topologies.tool_loop.substrate_tools", "make_run_topology_poll"),
    ("substrate.topologies.tool_loop.tools", "Tool"),
    ("substrate.topologies.tool_loop.tools", "full_suite"),
]
