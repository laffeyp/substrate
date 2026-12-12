# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Substrate toolkit — session-facing tool wrappers over substrate's own API.

Piece F. Seven tools total per the tech spec; this
module ships them in three sprints:

  - 226 (this file, initial): `run_topology`, `run_topology_poll`.
  - 227: `inspect_record` (progressive-disclosure + HMAC cursor).
  - 228: `list_records`, `list_topologies`, `list_applications`,
    `list_sessions`.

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
from substrate.kernel.kinds import RUN_STARTED
from substrate.kernel.log.record_reader import read_first_envelope, read_record
from substrate.record_views.graph import run_graph
from substrate.record_views.divergence import first_divergence
from substrate.record_views.narration import narrate, narration_summary
from substrate.agents.tools.tool import Tool, ToolContext
from substrate.tools import positive_int

# Sprint 072 named this file as a target for TOOL_NAME_* constants; the
# migration never landed. Drift-grooming 2026-09-02: each toolkit tool
# name is a Final[str] constant referenced at every Tool(name=...)
# declaration + describe string + docstring so a rename trips NameError
# at import instead of drifting silently on the wire.
TOOL_NAME_RUN_TOPOLOGY: Final[str] = "run_topology"
TOOL_NAME_RUN_TOPOLOGY_POLL: Final[str] = "run_topology_poll"
TOOL_NAME_INSPECT_RECORD: Final[str] = "inspect_record"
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


class InspectRecordArgs(Struct, frozen=True):
    """inspect_record's arguments, loose like `RunTopologyArgs`. `record` defaults to `UNSET` (the
    body names it as missing unless `continue_from` is given); `format` defaults to the body's
    "summary"; the rest default to `None`, which the body reads as absent."""

    record: Any = UNSET
    format: Any = "summary"
    filter: Any = None
    limit: Any = None
    continue_from: Any = None
    compare_record: Any = None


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


def _require_arg(value: Any, key: str, tool_name: str) -> Any:
    """Return `value` or raise ValueError naming the tool + the missing key (`value` is `UNSET` when
    the model sent no such key). The tool_loop layer catches ValueError and wraps it as
    `ToolResult(ok=False, error=<msg>)`; a typed message is what the model reads on the wire. A bare
    KeyError would surface as `error="'k'"` — cryptic, no tool context."""
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value


def _run_topology_impl(
    daemon_client: DaemonClient, args: RunTopologyArgs, ctx: ToolContext | None = None
) -> dict[str, Any]:
    """Called by the Tool's `run(args)` callable. `args` is the decoded `RunTopologyArgs` (native
    tool-calling routes named args as one dict, which `decode_args` converts; text-parse pushes the
    parsed dict too)."""
    name = str(_require_arg(args.name, "name", TOOL_NAME_RUN_TOPOLOGY))
    inputs = _require_arg(args.inputs, "inputs", TOOL_NAME_RUN_TOPOLOGY)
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
        output = _extract_terminal_output(record_root)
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
    name = str(_require_arg(args.name, "name", TOOL_NAME_RUN_TOPOLOGY_POLL))
    run_id = str(_require_arg(args.run_id, "run_id", TOOL_NAME_RUN_TOPOLOGY_POLL))
    response = daemon_client.topology_status(name, run_id)
    # Pass-through: the daemon side already shapes {status, record_root,
    # elapsed_seconds, output?}.
    return response


def _extract_terminal_output(record_root: str) -> Any:
    """Read the record's tail; return the payload of the last
    non-substrate.* envelope (the application terminal — Verdict,
    Solved, Synthesis). Returns None on empty record or read failure."""
    from pathlib import Path

    from substrate.kernel.log.record_reader import read_record

    try:
        envelopes = list(read_record(Path(record_root)))
    except Exception:  # noqa: BLE001 — a torn record is a real state, not our concern here; None output.
        return None
    for env in reversed(envelopes):
        kind = str(env.get("kind", ""))
        if kind.startswith("substrate."):
            continue
        return env.get("payload")
    return None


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


# ── inspect_record + progressive disclosure + HMAC cursor ────


_INSPECT_RECORD_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "record": {"type": "string"},
        "format": {
            "type": "string",
            "enum": ["summary", "narrate", "events", "first_divergence", "run_graph"],
        },
        "filter": {
            "type": "object",
            "properties": {
                "kinds": {"type": "array", "items": {"type": "string"}},
                "seq_range": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "minItems": 2,
                    "maxItems": 2,
                },
                "producer": {"type": "string"},
                "application": {"type": "string"},
                "time_range": {
                    "type": "array",
                    "items": {"type": "number"},
                    "minItems": 2,
                    "maxItems": 2,
                },
            },
        },
        "limit": {"type": "integer", "minimum": 1},
        "continue_from": {"type": "string"},
        "compare_record": {"type": "string"},
    },
    "required": ["record"],
    "x-args-passthrough": True,  # — hand run() the dict, not positional list.
}


_DEFAULT_INSPECT_CAP_TOKENS = 1024
_INSPECT_CAP_HEADROOM_FRAC = 0.25


def _cap_tokens(driver_context_tokens: int | None) -> int:
    """Budget cap,: both
    operands are token counts. `min(1024, 0.25 * driver_context_tokens)`.
    Fall back to 1024 when the caller cannot supply the context size."""
    if driver_context_tokens is None or driver_context_tokens <= 0:
        return _DEFAULT_INSPECT_CAP_TOKENS
    return min(_DEFAULT_INSPECT_CAP_TOKENS, int(driver_context_tokens * _INSPECT_CAP_HEADROOM_FRAC))


def _estimate_tokens(text: str) -> int:
    """`agents.token_count.count_tokens`, imported at call time (§ AG, K352): this module
    loads before the session package; the indirection also lets tests substitute a count."""
    from ...agents.token_count import count_tokens

    return count_tokens(text)


def _sign_cursor(payload: dict[str, Any], hmac_key: bytes) -> str:
    """Base64-encoded HMAC-SHA256 signature over `msgspec.json.encode(payload)`.
    The tool returns a `cursor` string opaque to the model: base64 of
    `<sig>.<payload_bytes>`. `_verify_cursor` splits and re-signs. Per-
    daemon-boot random key means a cursor is one-boot-live only, which
    matches the `_TOPOLOGY_RUNS` in-memory-only shape (§13.5 red-team)."""
    import base64
    import hashlib
    import hmac

    import msgspec

    payload_bytes = msgspec.json.encode(payload)
    signature = hmac.new(hmac_key, payload_bytes, hashlib.sha256).digest()
    # HMAC-SHA256 is always 32 bytes; use a fixed-width prefix, not a delimiter.
    # A delimiter (b".") collides when the signature contains 0x2E, which
    # happens with ~12% probability per cursor (root cause).
    return base64.urlsafe_b64encode(signature + payload_bytes).decode("ascii")


def _verify_cursor(cursor: str, hmac_key: bytes) -> dict[str, Any] | None:
    """Return the cursor's payload dict on valid signature; None otherwise.
    A tampered or otherwise-invalid cursor produces a typed
    ToolResult(ok=false) at the caller layer."""
    import base64
    import hashlib
    import hmac

    import msgspec

    try:
        raw = base64.urlsafe_b64decode(cursor.encode("ascii"))
        # HMAC-SHA256 is exactly 32 bytes; split at that boundary.
        if len(raw) < 32:
            return None
        signature, payload_bytes = raw[:32], raw[32:]
        expected = hmac.new(hmac_key, payload_bytes, hashlib.sha256).digest()
        if not hmac.compare_digest(signature, expected):
            return None
        data = msgspec.json.decode(payload_bytes)
    except (ValueError, msgspec.DecodeError, TypeError):
        return None
    return data if isinstance(data, dict) else None


def _extract_application_name(record_root: str) -> str | None:
    """The record's topology/application name: RunStarted.payload.name, written by the caller of
    `Runtime.run(..., name=...)` (). This used to read payload.topology as a string;
    payload.topology is the topology's STRUCTURE (a dict), so it never matched any real record.
    Reads only the record's first line (read_first_envelope)."""
    from pathlib import Path

    try:
        env = read_first_envelope(Path(record_root))
    except Exception:  # noqa: BLE001 — unreadable record: the filter treats it as no-match.
        return None
    if env is None or env.get("kind") != RUN_STARTED:
        return None
    payload = env.get("payload") or {}
    name = payload.get("name") if isinstance(payload, dict) else None
    return name if isinstance(name, str) else None


def _filter_events(envelopes: list[dict[str, Any]], filt: dict[str, Any]) -> list[dict[str, Any]]:
    """Apply the manifest-declared filter shape to a full envelope list.
    Empty filter returns everything. Order preserved."""
    kinds = set(filt.get("kinds") or [])
    seq_range = filt.get("seq_range")
    producer = filt.get("producer")
    time_range = filt.get("time_range")
    result: list[dict[str, Any]] = []
    for env in envelopes:
        if kinds and str(env.get("kind", "")) not in kinds:
            continue
        if isinstance(seq_range, list) and len(seq_range) == 2:
            seq = int(env.get("seq", -1))
            if seq < int(seq_range[0]) or seq > int(seq_range[1]):
                continue
        if producer is not None:
            producer_ref = env.get("producer") or {}
            if not isinstance(producer_ref, dict) or producer_ref.get("kind") != producer:
                continue
        if isinstance(time_range, list) and len(time_range) == 2:
            event_time = env.get("t")
            if event_time is None:
                continue
            if float(event_time) < float(time_range[0]) or float(event_time) > float(time_range[1]):
                continue
        result.append(env)
    return result


def _inspect_record_impl(
    args: InspectRecordArgs,
    ctx: ToolContext | None = None,
    *,
    hmac_key: bytes,
    driver_context_tokens: int | None,
) -> dict[str, Any]:
    """The inspect_record tool body. Five formats + five filters + a
    budget cap. On overflow, returns `{has_more, cursor}` — the model
    calls again with `continue_from=cursor` to paginate.

    Tampered cursor returns `{ok: false, error: "invalid cursor"}`; the
    caller's tool_loop layer wraps this into a ToolResult.
    """
    from pathlib import Path

    format_name = str(args.format)
    filt = args.filter or {}
    if not isinstance(filt, dict):
        raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: `filter` must be an object")
    continue_from = args.continue_from
    cap_tokens = _cap_tokens(driver_context_tokens)
    # `limit` caps events per page (format="events"). The schema advertised it and the code
    # never read it until
    page_limit = positive_int(args.limit, "limit", 10**9)

    if continue_from is not None:
        cursor_data = _verify_cursor(str(continue_from), hmac_key)
        if cursor_data is None:
            return {"ok": False, "error": f"{TOOL_NAME_INSPECT_RECORD}: invalid cursor"}
        record_root_str = str(cursor_data["record"])
        filt = {
            "kinds": cursor_data.get("kinds") or [],
            "seq_range": cursor_data.get("seq_range"),
            "producer": cursor_data.get("producer"),
            "application": cursor_data.get("application"),
        }
        start_seq = int(cursor_data["next_seq"])
    else:
        record_root_str = str(_require_arg(args.record, "record", TOOL_NAME_INSPECT_RECORD))
        start_seq = -1

    record_root = Path(record_root_str)
    # a path with no record read as an empty one, so a model that
    # mistyped the path got ok=True, total_events=0, finalised=False and reported
    # a real, finished record as unfinished. An absent record is an error.
    if not record_root.is_dir() or read_first_envelope(record_root) is None:
        raise ValueError(
            f"{TOOL_NAME_INSPECT_RECORD}: no record at {record_root_str}"
            + _records_near(record_root)
        )

    if format_name == "summary":
        summary = narration_summary(record_root)
        return {
            "format": "summary",
            "finalised": summary.finalised,
            "final_reason": summary.final_reason,
            "total_events": summary.total_events,
            "producers_started": summary.producers_started,
            "producers_completed": summary.producers_completed,
            "producers_cancelled": summary.producers_cancelled,
            "producers_failed": summary.producers_failed,
            "input_build_failures": summary.input_build_failures,
            "application_events": dict(summary.application_events),
        }

    if format_name == "run_graph":
        graph = run_graph(record_root)
        return {
            "format": "run_graph",
            "status": graph.status,
            "final_reason": graph.final_reason,
            "producers": [
                {
                    "kind": inst.kind,
                    "instance": inst.instance,
                    "status": inst.status,
                    "parent": inst.parent,
                    "trigger_id": inst.trigger_id,
                    "fired_seq": inst.fired_seq,
                    "started_seq": inst.started_seq,
                    "ended_seq": inst.ended_seq,
                    "emitted": list(inst.emitted),
                }
                for inst in graph.instances
            ],
        }

    if format_name == "first_divergence":
        compare_record = args.compare_record
        if not compare_record:
            raise ValueError(
                f"{TOOL_NAME_INSPECT_RECORD}: format='first_divergence' requires `compare_record`"
            )
        divergence = first_divergence(record_root, Path(str(compare_record)))
        if divergence is None:
            return {"format": "first_divergence", "diverged": False}
        return {
            "format": "first_divergence",
            "diverged": True,
            "seq": divergence.seq,
            "index": divergence.index,
            "kind_a": divergence.kind_a,
            "kind_b": divergence.kind_b,
        }

    if format_name == "narrate":
        lines = list(narrate(record_root))
        rendered = "\n".join(str(line) for line in lines)
        if _estimate_tokens(rendered) > cap_tokens:
            rendered = rendered[: cap_tokens * 4]
            return {
                "format": "narrate",
                "text": rendered,
                "has_more": True,
                "note": "truncated to fit token cap; call format='events' with a seq_range to page",
            }
        return {"format": "narrate", "text": rendered}

    if format_name == "events":
        if filt.get("application") is not None:
            record_app = _extract_application_name(record_root_str)
            if record_app != filt["application"]:
                return {"format": "events", "events": [], "has_more": False}
        envelopes = list(read_record(record_root, resolve_blobs=True))  # the model reads payloads
        filtered = _filter_events(envelopes, filt)
        if start_seq > 0:
            filtered = [env for env in filtered if int(env.get("seq", -1)) >= start_seq]
        collected: list[dict[str, Any]] = []
        running_tokens = 0
        for env in filtered:
            env_tokens = _estimate_tokens(str(env))
            if (
                running_tokens + env_tokens > cap_tokens or len(collected) >= page_limit
            ) and collected:
                cursor = _sign_cursor(
                    {
                        "record": record_root_str,
                        "kinds": list(filt.get("kinds") or []),
                        "seq_range": filt.get("seq_range"),
                        "producer": filt.get("producer"),
                        "application": filt.get("application"),
                        "next_seq": int(env.get("seq", -1)),
                    },
                    hmac_key,
                )
                return {
                    "format": "events",
                    "events": collected,
                    "has_more": True,
                    "cursor": cursor,
                }
            collected.append(env)
            running_tokens += env_tokens
        return {"format": "events", "events": collected, "has_more": False}

    raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: unknown format {format_name!r}")


_NEAR_RECORDS_SHOWN = 5
_NEAR_ENTRIES_READ = 50


def _records_near(path: Any) -> str:
    """The next move for a path with no record (K341): the records directly under it, or, when it
    does not exist, under the nearest folder above it that does. A model that dropped part of a long
    path (K340-Q-1: `.../seeded` called as `...`) gets the path it meant. At most
    `_NEAR_ENTRIES_READ` entries are read and `_NEAR_RECORDS_SHOWN` named; "" when none is found."""

    folder = path
    while not folder.is_dir():
        if folder.parent == folder:
            return ""
        folder = folder.parent
    found: list[str] = []
    try:
        entries = sorted(p for p in folder.iterdir() if p.is_dir())[:_NEAR_ENTRIES_READ]
    except OSError:
        return ""
    for child in entries:
        try:
            if read_first_envelope(child) is not None:
                found.append(str(child))
        except (OSError, ValueError):
            continue
        if len(found) == _NEAR_RECORDS_SHOWN:
            break
    if not found:
        return ""
    where = "it holds" if folder == path else f"the nearest folder that exists, {folder}, holds"
    if len(found) == 1:
        return f"; {where} one record. To read it, call {TOOL_NAME_INSPECT_RECORD} again with record={found[0]!r}"
    return (
        f"; {where} {len(found)} records: "
        + ", ".join(found)
        + f". Call {TOOL_NAME_INSPECT_RECORD} again with record set to the one you meant"
    )


def make_inspect_record(
    *,
    hmac_key: bytes | None = None,
    driver_context_tokens: int | None = None,
) -> Tool:
    """Sprint 227 — the `inspect_record` tool. Five formats
    (summary/narrate/events/first_divergence/run_graph); five filters
    (kinds/seq_range/producer/application/time_range); token-budget cap
    of `min(1024, 0.25 * driver_context_tokens)`; HMAC-signed cursor
    for pagination.

    `hmac_key` defaults to a fresh per-daemon-boot random key
    (`os.urandom(32)`). Cursors are one-boot-live only by design — a
    daemon restart invalidates every outstanding cursor, matching the
    same one-process lifetime as `_TOPOLOGY_RUNS`.

    `driver_context_tokens` is the calling session's context budget; the
    caller reads it from the session_registry and passes it here so the
    cap scales per-session.
    """
    import os as _os

    key = hmac_key if hmac_key is not None else _os.urandom(32)

    return Tool(
        name=TOOL_NAME_INSPECT_RECORD,
        describe=(
            f"{TOOL_NAME_INSPECT_RECORD}(record, "
            "format?=summary|narrate|events|first_divergence|run_graph, "
            "filter?={kinds,seq_range,producer,application,time_range}, continue_from?) -> "
            "{format, ..., has_more?, cursor?}"
        ),
        deterministic=False,
        run=partial(
            _inspect_record_impl, hmac_key=key, driver_context_tokens=driver_context_tokens
        ),
        schema=_INSPECT_RECORD_SCHEMA,
        args_type=InspectRecordArgs,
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
            row["topology"] = _extract_application_name(str(record_root_path))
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
    "make_inspect_record",
    "make_list_applications",
    "make_list_records",
    "make_list_sessions",
    "make_list_topologies",
    "make_run_topology",
    "make_run_topology_poll",
]

# spec-audit: 2026-09-01
