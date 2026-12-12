# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `inspect_record` tool: a model reads any record, a page at a time. Five formats
(summary, narrate, events, first_divergence, run_graph), five filters (kinds, seq_range,
producer, application, time_range), a token cap of `min(1024, 0.25 * context tokens)`, and an
HMAC-signed cursor for the next page."""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
from functools import partial
from pathlib import Path
from typing import Any

import msgspec
from msgspec import UNSET, Struct

from substrate.agents.token_count import count_tokens
from substrate.agents.tools.tool import (
    TOOL_NAME_INSPECT_RECORD,
    Tool,
    ToolContext,
    positive_integer,
    require_argument,
)
from substrate.kernel.log.record_reader import read_first_envelope, read_record
from substrate.record_views.divergence import first_divergence
from substrate.record_views.graph import run_graph
from substrate.record_views.narration import narrate, narration_summary
from substrate.record_views.summary import run_name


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


INSPECT_RECORD_SCHEMA: dict[str, Any] = {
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
    "x-args-passthrough": True,  # — hand run() the dict, not positional list.
}


DEFAULT_CAP_TOKENS = 1024
CAP_HEADROOM_FRACTION = 0.25


def cap_tokens(driver_context_tokens: int | None) -> int:
    """Budget cap,: both
    operands are token counts. `min(1024, 0.25 * driver_context_tokens)`.
    Fall back to 1024 when the caller cannot supply the context size."""
    if driver_context_tokens is None or driver_context_tokens <= 0:
        return DEFAULT_CAP_TOKENS
    return min(DEFAULT_CAP_TOKENS, int(driver_context_tokens * CAP_HEADROOM_FRACTION))


def sign_cursor(payload: dict[str, Any], hmac_key: bytes) -> str:
    """Base64-encoded HMAC-SHA256 signature over `msgspec.json.encode(payload)`, then the payload.
    The tool returns a `cursor` string opaque to the model; `verify_cursor` splits and re-signs.
    A key drawn at process start makes a cursor live for that process only."""
    payload_bytes = msgspec.json.encode(payload)
    signature = hmac.new(hmac_key, payload_bytes, hashlib.sha256).digest()
    # HMAC-SHA256 is always 32 bytes; use a fixed-width prefix, not a delimiter.
    # A delimiter (b".") collides when the signature contains 0x2E, which
    # happens with ~12% probability per cursor (root cause).
    return base64.urlsafe_b64encode(signature + payload_bytes).decode("ascii")


def verify_cursor(cursor: str, hmac_key: bytes) -> dict[str, Any] | None:
    """Return the cursor's payload dict on valid signature; None otherwise.
    The caller raises `ValueError` on None."""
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
            producer_reference = env.get("producer") or {}
            if (
                not isinstance(producer_reference, dict)
                or producer_reference.get("kind") != producer
            ):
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
    arguments: InspectRecordArgs,
    context: ToolContext | None = None,
    *,
    hmac_key: bytes,
    driver_context_tokens: int | None,
) -> dict[str, Any]:
    """The inspect_record tool body. Five formats + five filters + a
    budget cap. On overflow, returns `{has_more, cursor}` — the model
    calls again with `continue_from=cursor` to paginate.

    A tampered cursor raises `ValueError("inspect_record: invalid cursor")`; the loop records it as
    a failed call.
    """
    format_name = str(arguments.format)
    filt = arguments.filter or {}
    if not isinstance(filt, dict):
        raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: `filter` must be an object")
    continue_from = arguments.continue_from
    token_cap = cap_tokens(driver_context_tokens)
    # `limit` caps events per page (format="events"). The schema advertised it and the code
    # never read it until
    limit = arguments.limit

    if continue_from is not None:
        cursor_data = verify_cursor(str(continue_from), hmac_key)
        if cursor_data is None:
            raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: invalid cursor")
        record_root_text = str(cursor_data["record"])
        filt = {
            "kinds": cursor_data.get("kinds") or [],
            "seq_range": cursor_data.get("seq_range"),
            "producer": cursor_data.get("producer"),
            "application": cursor_data.get("application"),
            "time_range": cursor_data.get("time_range"),
        }
        start_seq = int(cursor_data["next_seq"])
        # Only an events read is paged, so a cursor carries on an events read, at the same page
        # size unless the call names another.
        format_name = "events"
        limit = cursor_data.get("limit") if limit is None else limit
    else:
        record_root_text = str(
            require_argument(arguments.record, "record", TOOL_NAME_INSPECT_RECORD)
        )
        start_seq = -1
    page_limit = positive_integer(limit, "limit", 10**9)

    record_root = Path(record_root_text)
    # a path with no record read as an empty one, so a model that
    # mistyped the path got ok=True, total_events=0, finalised=False and reported
    # a real, finished record as unfinished. An absent record is an error.
    if not record_root.is_dir() or read_first_envelope(record_root) is None:
        raise ValueError(
            f"{TOOL_NAME_INSPECT_RECORD}: no record at {record_root_text}"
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
        compare_record = arguments.compare_record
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
        if count_tokens(rendered) > token_cap:
            rendered = rendered[: token_cap * 4]
            return {
                "format": "narrate",
                "text": rendered,
                "has_more": True,
                "note": "truncated to fit token cap; call format='events' with a seq_range to page",
            }
        return {"format": "narrate", "text": rendered}

    if format_name == "events":
        if filt.get("application") is not None:
            record_app = run_name(record_root_text)
            if record_app != filt["application"]:
                return {"format": "events", "events": [], "has_more": False}
        envelopes = list(read_record(record_root, resolve_blobs=True))  # the model reads payloads
        filtered = _filter_events(envelopes, filt)
        if start_seq > 0:
            filtered = [env for env in filtered if int(env.get("seq", -1)) >= start_seq]
        collected: list[dict[str, Any]] = []
        running_tokens = 0
        for env in filtered:
            envelope_tokens = count_tokens(str(env))
            if (
                running_tokens + envelope_tokens > token_cap or len(collected) >= page_limit
            ) and collected:
                cursor = sign_cursor(
                    {
                        "record": record_root_text,
                        "kinds": list(filt.get("kinds") or []),
                        "seq_range": filt.get("seq_range"),
                        "producer": filt.get("producer"),
                        "application": filt.get("application"),
                        "time_range": filt.get("time_range"),
                        "next_seq": int(env.get("seq", -1)),
                        "limit": limit,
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
            running_tokens += envelope_tokens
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
        return (
            f"; {where} one record. To read it, call {TOOL_NAME_INSPECT_RECORD} again "
            f"with record={found[0]!r}"
        )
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
    """The `inspect_record` tool, one per caller.

    `hmac_key` defaults to a fresh `os.urandom(32)`, so a restart of the process invalidates every
    outstanding cursor. `driver_context_tokens` is the calling model's context size; the token cap
    is `min(1024, 0.25 * driver_context_tokens)`, and 1024 when it is None."""
    key = hmac_key if hmac_key is not None else os.urandom(32)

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
        schema=INSPECT_RECORD_SCHEMA,
        args_type=InspectRecordArgs,
    )
