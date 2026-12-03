# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The substrate names substrate-ui's import boundary depends on.

Each pair is `(path, name)`: substrate-ui's `substrate_boundary.py` does
`from <path> import <name>`. The 106 pairs below were copied once, by hand,
from that module's import statements (substrate-ui card 540) — 106 names across
32 substrate paths. This is a consumer-driven contract fixture: substrate owns
the list and the check (`test_substrate_ui_boundary_contract.py`), so a substrate
rename that would break substrate-ui fails substrate's own gate first.

The list is committed data. The contract test reads it; it does NOT import
across the repo boundary into substrate-ui at run time. When substrate-ui's
boundary surface changes, this file is re-derived from `substrate_boundary.py`
by hand and the count re-asserted.

The one aliased import — `from substrate.topologies import session as session_pkg`
— is recorded under its real substrate name, `session`, not the local alias:
the contract protects the attribute substrate actually exposes.
"""

from __future__ import annotations

# (substrate path, imported name). 106 pairs, 32 paths. Order follows
# substrate_boundary.py's import statements.
BOUNDARY_NAMES: list[tuple[str, str]] = [
    ("substrate", "api"),
    ("substrate.adapters", "CliResponder"),
    ("substrate.adapters", "DeterministicResponder"),
    ("substrate.adapters", "DriverParamKey"),
    ("substrate.adapters.harness_streams", "SUBSTRATE_MCP_SERVER"),
    ("substrate.adapters.models", "OllamaResponder"),
    ("substrate.adapters.models", "ollama_base_url"),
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
    ("substrate.constants", "PRODUCER_CANCELLED"),
    ("substrate.constants", "PRODUCER_STARTED"),
    ("substrate.errors", "RecordGapError"),
    ("substrate.testing", "assert_event"),
    ("substrate.testing", "assert_no_event"),
    ("substrate.topologies", "bundled"),
    ("substrate.topologies", "session"),
    ("substrate.topologies", "session_registry"),
    ("substrate.topologies.applications.best_of_n_verified", "best_of_n_verified_topology"),
    ("substrate.topologies.applications.fanout_review", "fanout_review_topology"),
    ("substrate.topologies.applications.pair_coding_composite", "pair_coding_application"),
    ("substrate.topologies.applications.registry", "load_manifests"),
    ("substrate.topologies.applications.registry", "spec_to_wire"),
    ("substrate.topologies.applications.research_sweep", "research_sweep_topology"),
    ("substrate.topologies.code_review", "DEFAULT_ROLES"),
    ("substrate.topologies.runs.run", "RunSpec"),
    ("substrate.topologies.session", "FileWritten"),
    ("substrate.topologies.session", "FinalAnswer"),
    ("substrate.topologies.session", "ModelReply"),
    ("substrate.topologies.session", "Park"),
    ("substrate.topologies.session", "Returned"),
    ("substrate.topologies.session", "SessionEndRequested"),
    ("substrate.topologies.session", "SessionWarning"),
    ("substrate.topologies.session", "ToolCall"),
    ("substrate.topologies.session", "ToolResult"),
    ("substrate.topologies.session", "UserMessage"),
    ("substrate.topologies.session", "session_topology"),
    ("substrate.topologies.session.environment", "session_baseline"),
    ("substrate.topologies.session.mcp_channel", "handle_jsonrpc"),
    ("substrate.topologies.session.model_class", "GuidanceLevel"),
    ("substrate.topologies.session.model_class", "LEVEL_BUNDLES"),
    ("substrate.topologies.session.model_class", "class_variant"),
    ("substrate.topologies.session.model_class", "classify"),
    ("substrate.topologies.session.model_class", "guidance_bundle"),
    ("substrate.topologies.session.model_class", "guidance_level"),
    ("substrate.topologies.session.roles", "resolve_role_prompt"),
    ("substrate.topologies.session.skills", "make_skill_tool"),
    ("substrate.topologies.session.transcript", "DriverContextCache"),
    ("substrate.topologies.session.transcript", "resolve_driver_context"),
    ("substrate.topologies.session.vocabulary", "Attachment"),
    ("substrate.topologies.session.vocabulary", "Control"),
    ("substrate.topologies.session.vocabulary", "FILE_WRITTEN"),
    ("substrate.topologies.session.vocabulary", "HANDOFF_DEFAULT"),
    ("substrate.topologies.session.vocabulary", "HandoffPosition"),
    ("substrate.topologies.session.vocabulary", "LANGUAGE_INTENTS"),
    ("substrate.topologies.session.vocabulary", "LEGACY_SESSION_KINDS"),
    ("substrate.topologies.session.vocabulary", "LENGTH_DEFAULT"),
    ("substrate.topologies.session.vocabulary", "LengthPosition"),
    ("substrate.topologies.session.vocabulary", "TONE_DEFAULT"),
    ("substrate.topologies.session.vocabulary", "TOPOLOGY_RUN_STARTED"),
    ("substrate.topologies.session.vocabulary", "TURN_END_KINDS"),
    ("substrate.topologies.session.vocabulary", "TonePosition"),
    ("substrate.topologies.session_registry", "PENDING_INTERRUPT"),
    ("substrate.topologies.session_registry", "SessionBusy"),
    ("substrate.topologies.session_registry", "_record_state"),
    ("substrate.topologies.session_registry", "_scan_record_status"),
    ("substrate.topologies.tool_loop", "INJECTED_EVENT_KINDS"),
    ("substrate.topologies.tool_loop", "tool_loop_topology"),
    ("substrate.topologies.tool_loop.background", "TABLE"),
    ("substrate.topologies.tool_loop.background", "TaskStatus"),
    ("substrate.topologies.tool_loop.delegate", "SESSION_ENDED_MID_DELEGATE"),
    ("substrate.topologies.tool_loop.delegate", "make_delegate"),
    ("substrate.topologies.tool_loop.delegate", "prefix_context_slice"),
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
