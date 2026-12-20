# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the `inspect_record` tool, with which a model reads a run record a page at a time."""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
from collections.abc import Callable
from enum import StrEnum
from itertools import islice
from pathlib import Path
from typing import Any, SupportsInt

import msgspec
from msgspec import UNSET, Struct

from substrate.record.projections.divergence import first_divergence
from substrate.record.projections.graph import ProducerInstance, run_graph
from substrate.record.projections.narration import narrate, narration_summary
from substrate.record.projections.summary import run_name
from substrate.record.record_reader import read_first_envelope, read_record
from substrate_language_models.token_count import count_tokens
from substrate_tools.tool import TOOL_NAME_INSPECT_RECORD, Tool, ToolContext
from substrate_tools.utils import positive_integer, require_argument


class RecordFormat(StrEnum):
    SUMMARY = "summary"
    NARRATE = "narrate"
    EVENTS = "events"
    FIRST_DIVERGENCE = "first_divergence"
    RUN_GRAPH = "run_graph"


class InspectRecordArgs(Struct, frozen=True):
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
        "format": {"type": "string", "enum": [known.value for known in RecordFormat]},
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
    "x-args-passthrough": True,
}


DEFAULT_CAP_TOKENS = 1024
CAP_HEADROOM_FRACTION = 0.25
_CHARS_OF_A_TOKEN = 4
_NO_LIMIT = 10**9
_NEAR_RECORDS_SHOWN = 5
_NEAR_ENTRIES_READ = 50


def cap_tokens(driver_context_tokens: int | None) -> int:
    if driver_context_tokens is None or driver_context_tokens <= 0:
        return DEFAULT_CAP_TOKENS
    return min(DEFAULT_CAP_TOKENS, int(driver_context_tokens * CAP_HEADROOM_FRACTION))


def sign_cursor(payload: dict[str, Any], hmac_key: bytes) -> str:
    payload_bytes = msgspec.json.encode(payload)
    signature = hmac.new(hmac_key, payload_bytes, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(signature + payload_bytes).decode("ascii")


def verify_cursor(cursor: str, hmac_key: bytes) -> dict[str, Any] | None:
    try:
        raw = base64.urlsafe_b64decode(cursor.encode("ascii"))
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


class _Request:
    def __init__(
        self,
        record: str,
        format: str,
        wanted: dict[str, Any],
        limit: str | SupportsInt | None,
        next_seq: int = 0,
        compare_record: object = None,
    ) -> None:
        self._record = record
        self._format = format
        self._wanted = wanted
        self._limit = limit
        self._next_seq = next_seq
        self._compare_record = compare_record

    @property
    def record(self) -> str:
        return self._record

    @property
    def format(self) -> str:
        return self._format

    @property
    def wanted(self) -> dict[str, Any]:
        return self._wanted

    @property
    def limit(self) -> str | SupportsInt | None:
        return self._limit

    @property
    def next_seq(self) -> int:
        return self._next_seq

    @property
    def compare_record(self) -> object:
        return self._compare_record

    @property
    def root(self) -> Path:
        return Path(self.record)


class _RecordInspector:
    def __init__(self, hmac_key: bytes, token_cap: int) -> None:
        self._hmac_key = hmac_key
        self._token_cap = token_cap
        self._readers: dict[str, Callable[[_Request], dict[str, Any]]] = {
            RecordFormat.SUMMARY: _summary,
            RecordFormat.NARRATE: self._narration,
            RecordFormat.EVENTS: self._events,
            RecordFormat.FIRST_DIVERGENCE: _divergence,
            RecordFormat.RUN_GRAPH: _graph,
        }

    def inspect(
        self, arguments: InspectRecordArgs, context: ToolContext | None = None
    ) -> dict[str, Any]:
        request = self._request(arguments)
        positive_integer(request.limit, "limit", _NO_LIMIT)
        if not request.root.is_dir() or read_first_envelope(request.root) is None:
            raise ValueError(
                f"{TOOL_NAME_INSPECT_RECORD}: no record at {request.record}"
                + _records_near(request.root)
            )
        read = self._readers.get(request.format)
        if read is None:
            raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: unknown format {request.format!r}")
        return read(request)

    def _request(self, arguments: InspectRecordArgs) -> _Request:
        wanted = arguments.filter or {}
        if not isinstance(wanted, dict):
            raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: `filter` must be an object")
        if arguments.continue_from is not None:
            return self._continued(str(arguments.continue_from), arguments.limit)
        return _Request(
            record=str(require_argument(arguments.record, "record", TOOL_NAME_INSPECT_RECORD)),
            format=str(arguments.format),
            wanted=wanted,
            limit=arguments.limit,
            compare_record=arguments.compare_record,
        )

    def _continued(self, continue_from: str, limit: str | SupportsInt | None) -> _Request:
        cursor = verify_cursor(continue_from, self._hmac_key)
        if cursor is None:
            raise ValueError(f"{TOOL_NAME_INSPECT_RECORD}: invalid cursor")
        return _Request(
            record=str(cursor["record"]),
            format=RecordFormat.EVENTS.value,
            wanted=cursor,
            limit=cursor.get("limit") if limit is None else limit,
            next_seq=int(cursor["next_seq"]),
        )

    def _narration(self, request: _Request) -> dict[str, Any]:
        text = "\n".join(str(line) for line in narrate(request.root))
        if count_tokens(text) <= self._token_cap:
            return {"format": request.format, "text": text}
        return {
            "format": request.format,
            "text": text[: self._token_cap * _CHARS_OF_A_TOKEN],
            "has_more": True,
            "note": "truncated to fit token cap; call format='events' with a seq_range to page",
        }

    def _events(self, request: _Request) -> dict[str, Any]:
        found = _wanted_events(request)
        page = self._page(found, positive_integer(request.limit, "limit", _NO_LIMIT))
        answer: dict[str, Any] = {"format": request.format, "events": page, "has_more": False}
        if len(page) < len(found):
            cursor = _cursor(request, next_seq=int(found[len(page)]["seq"]))
            answer.update({"has_more": True, "cursor": sign_cursor(cursor, self._hmac_key)})
        return answer

    def _page(self, found: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
        page: list[dict[str, Any]] = []
        tokens = 0
        for envelope in found[:limit]:
            tokens += count_tokens(str(envelope))
            if page and tokens > self._token_cap:
                break
            page.append(envelope)
        return page


def _summary(request: _Request) -> dict[str, Any]:
    summary = narration_summary(request.root)
    return {
        "format": request.format,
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


def _graph(request: _Request) -> dict[str, Any]:
    graph = run_graph(request.root)
    return {
        "format": request.format,
        "status": graph.status,
        "final_reason": graph.final_reason,
        "producers": [_described(instance) for instance in graph.instances],
    }


def _described(instance: ProducerInstance) -> dict[str, Any]:
    return {
        "kind": instance.kind,
        "instance": instance.instance,
        "status": instance.status,
        "parent": instance.parent,
        "trigger_id": instance.trigger_id,
        "fired_seq": instance.fired_seq,
        "started_seq": instance.started_seq,
        "ended_seq": instance.ended_seq,
        "emitted": list(instance.emitted),
    }


def _divergence(request: _Request) -> dict[str, Any]:
    if not request.compare_record:
        raise ValueError(
            f"{TOOL_NAME_INSPECT_RECORD}: format='first_divergence' requires `compare_record`"
        )
    divergence = first_divergence(request.root, Path(str(request.compare_record)))
    if divergence is None:
        return {"format": request.format, "diverged": False}
    return {
        "format": request.format,
        "diverged": True,
        "seq": divergence.seq,
        "index": divergence.index,
        "kind_a": divergence.kind_a,
        "kind_b": divergence.kind_b,
    }


def _wanted_events(request: _Request) -> list[dict[str, Any]]:
    application = request.wanted.get("application")
    if application is not None and run_name(request.record) != application:
        return []
    envelopes = list(read_record(request.root, resolve_blobs=True))
    return [
        envelope
        for envelope in envelopes
        if int(envelope["seq"]) >= request.next_seq and _is_wanted(envelope, request.wanted)
    ]


def _is_wanted(envelope: dict[str, Any], wanted: dict[str, Any]) -> bool:
    kinds, producer = wanted.get("kinds"), wanted.get("producer")
    if kinds and str(envelope["kind"]) not in set(kinds):
        return False
    if not _is_within(envelope["seq"], wanted.get("seq_range"), int):
        return False
    if producer is not None and (envelope.get("producer") or {}).get("kind") != producer:
        return False
    return _is_within(envelope.get("t"), wanted.get("time_range"), float)


def _is_within(value: float | None, bounds: object, number: Callable[[str | float], float]) -> bool:
    if not isinstance(bounds, list) or len(bounds) != 2:
        return True
    if value is None:
        return False
    low, high = bounds
    return not (number(value) < number(low) or number(value) > number(high))


def _cursor(request: _Request, *, next_seq: int) -> dict[str, Any]:
    wanted = request.wanted
    return {
        "record": request.record,
        "kinds": list(wanted.get("kinds") or []),
        "seq_range": wanted.get("seq_range"),
        "producer": wanted.get("producer"),
        "application": wanted.get("application"),
        "time_range": wanted.get("time_range"),
        "next_seq": next_seq,
        "limit": request.limit,
    }


def _records_near(path: Path) -> str:
    folder = next((folder for folder in (path, *path.parents) if folder.is_dir()), None)
    found = _records_in(folder) if folder is not None else []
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


def _records_in(folder: Path) -> list[str]:
    try:
        children = sorted(child for child in folder.iterdir() if child.is_dir())
    except OSError:
        return []
    records = (str(child) for child in children[:_NEAR_ENTRIES_READ] if _holds_a_record(child))
    return list(islice(records, _NEAR_RECORDS_SHOWN))


def _holds_a_record(folder: Path) -> bool:
    try:
        return read_first_envelope(folder) is not None
    except (OSError, ValueError):
        return False


def make_inspect_record(
    *,
    hmac_key: bytes | None = None,
    driver_context_tokens: int | None = None,
) -> Tool:
    key = hmac_key if hmac_key is not None else os.urandom(32)
    inspector = _RecordInspector(key, cap_tokens(driver_context_tokens))
    return Tool(
        name=TOOL_NAME_INSPECT_RECORD,
        describe=(
            f"{TOOL_NAME_INSPECT_RECORD}(record, "
            "format?=summary|narrate|events|first_divergence|run_graph, "
            "filter?={kinds,seq_range,producer,application,time_range}, continue_from?) -> "
            "{format, ..., has_more?, cursor?}"
        ),
        deterministic=False,
        run=inspector.inspect,
        schema=INSPECT_RECORD_SCHEMA,
        args_type=InspectRecordArgs,
    )
