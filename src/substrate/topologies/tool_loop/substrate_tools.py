# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Substrate toolkit — session-facing tool wrappers over substrate's own API.

Piece F. Six tools, shipped in two sprints:

  - 226 (this file, initial): `run_topology`, `run_topology_poll`.
  - 228: `list_records`, `list_topologies`, `list_applications`,
    `list_sessions`.

The seventh, `inspect_record` (sprint 227), reads any record and lives in
`substrate.agents.tools.record_tools`.

Every tool carries its own JSON schema on `Tool.schema` per
`tools.py:64`, so native tool-calling sees it via `ollama_tools` at
`tools.py:357` through `_schema_for`'s fallback to the Tool's own schema.

`daemon_client` is injected — the module receives an object whose
methods match `substrate._daemon`'s wire client (`run_topology`,
`topology_status`). The real client in production is
`substrate._daemon`; tests inject a stub. This lets the tool run
against a co-resident daemon (same process, direct dispatch) or a
remote one (HTTP over UDS/TCP) — the seam is the same.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import partial
from pathlib import Path
from typing import Any, Final, Protocol

from msgspec import UNSET, Struct

from ...kernel.kinds import RunStatus
from substrate.agents.tools.record_tools import TOOL_NAME_INSPECT_RECORD
from substrate.agents.tools.tool import Tool, ToolContext, positive_int, require_argument
from substrate.record_views.summary import run_name, terminal_output

# Sprint 072 named this file as a target for TOOL_NAME_* constants; the
# migration never landed. Drift-grooming 2026-09-02: each toolkit tool
# name is a Final[str] constant referenced at every Tool(name=...)
# declaration + describe string + docstring so a rename trips NameError
# at import instead of drifting silently on the wire.
TOOL_NAME_RUN_TOPOLOGY: Final[str] = "run_topology"
TOOL_NAME_RUN_TOPOLOGY_POLL: Final[str] = "run_topology_poll"
TOOL_NAME_LIST_RECORDS: Final[str] = "list_records"
TOOL_NAME_LIST_TOPOLOGIES: Final[str] = "list_topologies"
TOOL_NAME_LIST_APPLICATIONS: Final[str] = "list_applications"
TOOL_NAME_LIST_SESSIONS: Final[str] = "list_sessions"

TOOLKIT_TOOL_NAMES: Final[frozenset[str]] = frozenset(
    {
        TOOL_NAME_RUN_TOPOLOGY,
        TOOL_NAME_RUN_TOPOLOGY_POLL,
        TOOL_NAME_INSPECT_RECORD,
        TOOL_NAME_LIST_RECORDS,
        TOOL_NAME_LIST_TOPOLOGIES,
        TOOL_NAME_LIST_APPLICATIONS,
        TOOL_NAME_LIST_SESSIONS,
    }
)


class DaemonClient(Protocol):
    """The wire-client shape substrate_tools needs. `substrate._daemon`
    is the shipped implementation. Tests inject a stub that satisfies
    the two methods this module calls."""

    def run_topology(
        self,
        application_name: str,
        inputs: dict[str, Any],
        *,
        bundle: str | None = ...,
        baseline: dict[str, Any] | None = ...,
        context: dict[str, Any] | None = ...,
        await_completion: bool = ...,
        timeout_seconds: float = ...,
    ) -> dict[str, Any]: ...

    def topology_status(self, application_name: str, run_id: str) -> dict[str, Any]: ...


_RUN_TOPOLOGY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "inputs": {"type": "object"},
        "bundle": {"type": "string"},
        "baseline": {"type": "object"},
        "context": {"type": "object"},
        "await_completion": {"type": "boolean"},
        "timeout_seconds": {"type": "number"},
    },
    "required": ["name", "inputs"],
    # pass named args through as ONE dict (delegate's shape).
    # Without this the tool_loop's _named_to_positional walks the schema
    # in property order and hands run() a positional list, which does not
    # decode to the named fields `RunTopologyArgs` reads.
    "x-args-passthrough": True,
}


_RUN_TOPOLOGY_POLL_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "run_id": {"type": "string"},
    },
    "required": ["name", "run_id"],
    "x-args-passthrough": True,  # — see _RUN_TOPOLOGY_SCHEMA.
}


class RunTopologyArgs(Struct, frozen=True):
    """run_topology's arguments: the properties of its schema. `ToolCall.args` stays `[dict]` (the
    schema carries `x-args-passthrough`); `decode_args` converts that dict. Every field is `Any`: the
    body owns the coercion and the error text the model reads; the Struct is only the named decode
    target. A field the body tests for presence (`name`, `inputs`, `await_completion`,
    `timeout_seconds`) defaults to `UNSET`, so an absent key and an explicit null stay distinct."""

    name: Any = UNSET
    inputs: Any = UNSET
    bundle: Any = None
    baseline: Any = None
    context: Any = None
    await_completion: Any = UNSET
    timeout_seconds: Any = UNSET


class RunTopologyPollArgs(Struct, frozen=True):
    """run_topology_poll's arguments, loose like `RunTopologyArgs`: the body owns the
    required-argument check and its error text."""

    name: Any = UNSET
    run_id: Any = UNSET


class ListRecordsArgs(Struct, frozen=True):
    """list_records' arguments, loose like `RunTopologyArgs`. `since_ts` defaults to `UNSET`: the body
    converts it with `float()` whenever the key is present, so a present null still raises."""

    status: Any = None
    since_ts: Any = UNSET
    topology: Any = None
    session_name: Any = None
    limit: Any = None


class ListTopologiesArgs(Struct, frozen=True):
    """list_topologies takes no arguments."""


class ListApplicationsArgs(Struct, frozen=True):
    """list_applications takes no arguments."""


class ListSessionsArgs(Struct, frozen=True):
    """list_sessions takes no arguments."""


def _run_topology_impl(
    daemon_client: DaemonClient, args: RunTopologyArgs, ctx: ToolContext | None = None
) -> dict[str, Any]:
    """Called by the Tool's `run(args)` callable. `args` is the decoded `RunTopologyArgs` (native
    tool-calling routes named args as one dict, which `decode_args` converts; text-parse pushes the
    parsed dict too)."""
    name = str(require_argument(args.name, "name", TOOL_NAME_RUN_TOPOLOGY))
    inputs = require_argument(args.inputs, "inputs", TOOL_NAME_RUN_TOPOLOGY)
    # `inputs` must be an object. Sprint 052 widened the check to Mapping when inputs arrived
    # sealed (MappingProxyType); since K267 a Producer's input is a plain decode of the record,
    # and `dict(...)` is the daemon call's own copy.
    if not isinstance(inputs, Mapping):
        raise ValueError(
            f"{TOOL_NAME_RUN_TOPOLOGY}: `inputs` must be an object; got {type(inputs).__name__}"
        )
    inputs = dict(inputs)
    kwargs: dict[str, Any] = {}
    if args.bundle is not None:
        kwargs["bundle"] = str(args.bundle)
    if args.baseline is not None:
        kwargs["baseline"] = args.baseline
    if args.context is not None:
        kwargs["context"] = args.context
    if args.await_completion is not UNSET:
        kwargs["await_completion"] = bool(args.await_completion)
    if args.timeout_seconds is not UNSET:
        kwargs["timeout_seconds"] = float(args.timeout_seconds)
    response = daemon_client.run_topology(name, inputs, **kwargs)
    # Normalize to the shape the tech spec names: {output, child_root, run_id}
    # for finalised; {run_id, record_root, status} for async.
    if response.get("status") == RunStatus.FINALISED:
        # Pull the terminal envelope's payload as `output` — same as
        # 's status handler does. Kept here (rather than on
        # the daemon side) so a synchronous run also returns output
        # without a follow-up status call.
        record_root = response["record_root"]
        output = terminal_output(record_root)
        return {
            "run_id": response["run_id"],
            "child_root": record_root,
            "status": "finalised",
            "output": output,
        }
    return {
        "run_id": response["run_id"],
        "record_root": response["record_root"],
        "status": response.get("status", "running"),
    }


def _run_topology_poll_impl(
    daemon_client: DaemonClient, args: RunTopologyPollArgs, ctx: ToolContext | None = None
) -> dict[str, Any]:
    name = str(require_argument(args.name, "name", TOOL_NAME_RUN_TOPOLOGY_POLL))
    run_id = str(require_argument(args.run_id, "run_id", TOOL_NAME_RUN_TOPOLOGY_POLL))
    response = daemon_client.topology_status(name, run_id)
    # Pass-through: the daemon side already shapes {status, record_root,
    # elapsed_seconds, output?}.
    return response


def make_run_topology(daemon_client: DaemonClient) -> Tool:
    """Sprint 226 — the `run_topology` tool. A session model calls
    `run_topology(name="code_review", inputs={repo: "."})` and the child
    run's Verdict flows back as the tool result's `output` field."""
    return Tool(
        name=TOOL_NAME_RUN_TOPOLOGY,
        describe=(
            f"{TOOL_NAME_RUN_TOPOLOGY}(name, inputs, bundle?, baseline?, context?, "
            "await_completion?=true, timeout_seconds?=600) -> "
            "{output, child_root, run_id} on completion OR {run_id, "
            "record_root, status:'running'} when await_completion=false"
        ),
        deterministic=False,
        run=partial(_run_topology_impl, daemon_client),
        schema=_RUN_TOPOLOGY_SCHEMA,
        args_type=RunTopologyArgs,
    )


def make_run_topology_poll(daemon_client: DaemonClient) -> Tool:
    """Sprint 226 — the `run_topology_poll` tool. Called with the
    `run_id` a prior `run_topology(await_completion=false)` returned."""
    return Tool(
        name=TOOL_NAME_RUN_TOPOLOGY_POLL,
        describe=(
            f"{TOOL_NAME_RUN_TOPOLOGY_POLL}(name, run_id) -> "
            "{status, record_root, output?, elapsed_seconds}"
        ),
        deterministic=False,
        run=partial(_run_topology_poll_impl, daemon_client),
        schema=_RUN_TOPOLOGY_POLL_SCHEMA,
        args_type=RunTopologyPollArgs,
    )


# ── four list-* read-only tool wrappers ─────────────────────


class _SessionRegistryLike(Protocol):
    """The subset of substrate.session.registry.SessionRegistry
    substrate_tools reaches. Duck-typed for testability."""

    def list_all(self) -> list[Any]: ...


_LIST_RECORDS_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "status": {"type": "string"},
        "since_ts": {"type": "number"},
        "topology": {"type": "string"},
        "session_name": {"type": "string"},
        "limit": {"type": "integer", "minimum": 1},
    },
    "x-args-passthrough": True,  # — the Struct is decoded from the one dict.
}

_LIST_TOPOLOGIES_SCHEMA: dict[str, Any] = {"type": "object", "properties": {}}
_LIST_APPLICATIONS_SCHEMA: dict[str, Any] = {"type": "object", "properties": {}}
_LIST_SESSIONS_SCHEMA: dict[str, Any] = {"type": "object", "properties": {}}


def _make_list_records_impl(
    records_root: Path, args: ListRecordsArgs, ctx: ToolContext | None = None
) -> dict[str, Any]:
    """Walk `<records_root>/<sid>/manifest.json` plus `<records_root>/runs/*/`;
    newest first per the card. Filters: status, since_ts, topology,
    session_name. Default limit 20.

    The `topology` filter reads the record's `substrate.RunStarted`
    payload.topology (or payload.config.topology depending on version).
    A missing record dir on a session with a manifest entry contributes
    a row with `record_root: null` so an operator can see fresh sessions
    that never wrote.
    """
    import json
    import time

    status_want = args.status
    since_ts = float(args.since_ts) if args.since_ts is not UNSET else None
    topology_want = args.topology
    session_name_want = args.session_name
    limit = positive_int(args.limit, "limit", 20)

    rows: list[dict[str, Any]] = []
    if not records_root.is_dir():
        return {"records": [], "count": 0}
    for entry in records_root.iterdir():
        if not entry.is_dir():
            continue
        manifest_path = entry / "manifest.json"
        record_root_path = entry / "record" if (entry / "record").exists() else entry
        manifest_topology: Any = None
        row: dict[str, Any] = {
            "session_id": entry.name,
            "record_root": str(record_root_path) if record_root_path.exists() else None,
            "created_at": None,
            "status": None,
            "name": None,
            "topology": None,
        }
        if manifest_path.exists():
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                row["created_at"] = manifest.get("created_at")
                row["status"] = manifest.get("status")
                row["name"] = manifest.get("name")
                manifest_topology = manifest.get("topology")
            except (OSError, ValueError):
                continue
        if row["created_at"] is None:
            try:
                row["created_at"] = entry.stat().st_mtime
            except OSError:
                row["created_at"] = 0.0
        if record_root_path.exists():
            row["topology"] = run_name(str(record_root_path))
        if row["topology"] is None and isinstance(manifest_topology, str):
            row["topology"] = manifest_topology
        rows.append(row)

    def _include(row: dict[str, Any]) -> bool:
        if status_want is not None and row["status"] != status_want:
            return False
        if since_ts is not None and float(row.get("created_at") or 0.0) < since_ts:
            return False
        if topology_want is not None and row.get("topology") != topology_want:
            return False
        if session_name_want is not None and row.get("name") != session_name_want:
            return False
        return True

    rows = [row for row in rows if _include(row)]
    rows.sort(key=lambda r: float(r.get("created_at") or 0.0), reverse=True)
    rows = rows[:limit]
    return {"records": rows, "count": len(rows), "generated_at": time.time()}


def _make_list_topologies_impl(
    _args: ListTopologiesArgs, ctx: ToolContext | None = None
) -> dict[str, Any]:
    from substrate import topologies as bundled

    return {"topologies": bundled.names()}


def _make_list_applications_impl(
    app_registry: dict[str, Any], _args: ListApplicationsArgs, ctx: ToolContext | None = None
) -> dict[str, Any]:
    """Reads the application catalog dict piece E's `load_manifests`
    returns. Values are `ApplicationSpec` msgspec Structs; the wire
    shape returns their names + descriptions (a browsing surface)."""
    entries = [
        {
            "name": spec.name,
            "description": spec.description,
            "runs": spec.runs,
            "output_kind": spec.output_kind,
        }
        for spec in app_registry.values()
    ]
    return {"applications": entries, "count": len(entries)}


def _make_list_sessions_impl(
    session_registry: _SessionRegistryLike,
    _args: ListSessionsArgs,
    ctx: ToolContext | None = None,
) -> dict[str, Any]:
    """Two buckets: live + parked. Reads `SessionStatus` members off the
    manifest so a rename or a new bucket lands at import via NameError
    instead of drifting silently on the wire (promoted
    STATUS_* constants to a StrEnum)."""
    from substrate.session.registry import SessionStatus

    live: list[dict[str, Any]] = []
    parked: list[dict[str, Any]] = []
    for manifest in session_registry.list_all():
        entry = {
            "session_id": manifest.session_id,
            "name": manifest.name,
            "driver": manifest.driver,
            "workspace": manifest.workspace,
        }
        try:
            status = SessionStatus(manifest.status)
        except ValueError:
            continue
        if status is SessionStatus.RUNNING:
            live.append(entry)
        elif status is SessionStatus.PARKED:
            parked.append(entry)
    return {"live": live, "parked": parked}


def make_list_records(records_root: Path) -> Tool:
    """Sprint 228 — list_records. Walks the on-disk sessions catalog."""
    return Tool(
        name=TOOL_NAME_LIST_RECORDS,
        describe=(
            f"{TOOL_NAME_LIST_RECORDS}(status?, since_ts?, topology?, session_name?, "
            "limit?=20) -> "
            "{records: [{session_id, record_root, created_at, status, name, topology}], count}"
        ),
        deterministic=False,
        run=partial(_make_list_records_impl, records_root),
        schema=_LIST_RECORDS_SCHEMA,
        args_type=ListRecordsArgs,
    )


def make_list_topologies() -> Tool:
    """Sprint 228 — list_topologies. Enumerates the BUNDLED registry."""
    return Tool(
        name=TOOL_NAME_LIST_TOPOLOGIES,
        describe=f"{TOOL_NAME_LIST_TOPOLOGIES}() -> {{topologies: [<name>, ...]}}",
        deterministic=True,
        run=_make_list_topologies_impl,
        schema=_LIST_TOPOLOGIES_SCHEMA,
        args_type=ListTopologiesArgs,
    )


def make_list_applications(app_registry: dict[str, Any]) -> Tool:
    """Sprint 228 — list_applications. Piece E's `_APPLICATIONS` dict."""
    return Tool(
        name=TOOL_NAME_LIST_APPLICATIONS,
        describe=(
            f"{TOOL_NAME_LIST_APPLICATIONS}() -> "
            "{applications: [{name, description, runs, output_kind}], count}"
        ),
        deterministic=False,
        run=partial(_make_list_applications_impl, app_registry),
        schema=_LIST_APPLICATIONS_SCHEMA,
        args_type=ListApplicationsArgs,
    )


def make_list_sessions(session_registry: _SessionRegistryLike) -> Tool:
    """Sprint 228 — list_sessions. Live + parked buckets from piece C."""
    return Tool(
        name=TOOL_NAME_LIST_SESSIONS,
        describe=f"{TOOL_NAME_LIST_SESSIONS}() -> {{live: [...], parked: [...]}}",
        deterministic=False,
        run=partial(_make_list_sessions_impl, session_registry),
        schema=_LIST_SESSIONS_SCHEMA,
        args_type=ListSessionsArgs,
    )


__all__ = [
    "DaemonClient",
    "make_list_applications",
    "make_list_records",
    "make_list_sessions",
    "make_list_topologies",
    "make_run_topology",
    "make_run_topology_poll",
]

# spec-audit: 2026-09-01
