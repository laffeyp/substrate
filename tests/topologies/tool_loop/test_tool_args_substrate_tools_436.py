# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 436 — the substrate_tools makers read typed args.

`run_topology`, `run_topology_poll`, `inspect_record` and `list_records` are passthrough tools
(their schemas carry `x-args-passthrough`): each gets an all-`Any` Struct, the body keeps its
validation and error text, and the schema dict is unchanged. `list_topologies`,
`list_applications` and `list_sessions` take no arguments and get an empty Struct whose
`args_schema` equals the schema.

For each tool the tables pin what the pre-seam body produced: the recorded `ToolCall.args` from
`parse_tool_call`, the body outcome (the decoded result, or the exception type and text), and every
call the body made to the stubbed `DaemonClient`. The passthrough tools run wrong-shape inputs (a
missing required key, a wrong-typed `inputs`, stringified numbers, nulls, unknown keys) so a strictly
typed field, the class sprint 434's first pass broke, shows as a difference from the pinned outcome.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any, get_type_hints

import msgspec
import pytest

from substrate import topologies as bundled
from substrate.topologies.tool_loop import substrate_tools as new
from substrate.topologies.tool_loop.substrate_tools import (
    InspectRecordArgs,
    ListApplicationsArgs,
    ListRecordsArgs,
    ListSessionsArgs,
    ListTopologiesArgs,
    RunTopologyArgs,
    RunTopologyPollArgs,
)
from substrate.tools.tools import (
    Tool,
    _schema_for,
    args_schema,
    ollama_tools,
    parse_tool_call,
    required_params,
)
from tests.support.tool_bytes import at_root, mask_root, outcome, run_decoded

_KEY = b"k" * 32


class _Client:
    """A DaemonClient stub: records every call, returns the queued response."""

    def __init__(self, run_response: dict[str, Any], status_response: dict[str, Any]) -> None:
        self.calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []
        self.run_response = run_response
        self.status_response = status_response

    def run_topology(self, application_name: str, inputs: Any, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(("run_topology", (application_name, inputs), dict(kwargs)))
        return self.run_response

    def topology_status(self, application_name: str, run_id: str) -> dict[str, Any]:
        self.calls.append(("topology_status", (application_name, run_id), {}))
        return self.status_response


_RUNNING = {"run_id": "s_1", "record_root": "/nowhere/rec", "status": "running"}
_FINALISED = {"run_id": "s_2", "record_root": "/nowhere/rec", "status": "finalised"}
_STATUS = {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}


def _calls(name: str, named: dict[str, Any], suite: dict[str, Tool]) -> list[Any]:
    kind, (called, args) = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == name
    return list(args)


def _observe(name: str, tool: Tool, named: dict[str, Any]) -> tuple[list[Any], tuple[str, Any]]:
    """The recorded list for `named` and the body outcome: `("ok", the decoded result)` or the
    exception type and text. The decode does not mutate the record."""
    args = _calls(name, named, {name: tool})
    before = msgspec.json.encode(args)
    kind, text = outcome(lambda a: run_decoded(tool, a), list(args))
    assert msgspec.json.encode(args) == before, named
    return args, ((kind, json.loads(text)) if kind == "ok" else (kind, text))


# ------------------------------------------------------------------ the Structs


@pytest.mark.parametrize(
    ("struct", "tool_name", "fields"),
    [
        (
            RunTopologyArgs,
            "run_topology",
            [
                "name",
                "inputs",
                "bundle",
                "baseline",
                "context",
                "await_completion",
                "timeout_seconds",
            ],
        ),
        (RunTopologyPollArgs, "run_topology_poll", ["name", "run_id"]),
        (
            InspectRecordArgs,
            "inspect_record",
            ["record", "format", "filter", "limit", "continue_from", "compare_record"],
        ),
        (
            ListRecordsArgs,
            "list_records",
            ["status", "since_ts", "topology", "session_name", "limit"],
        ),
    ],
)
def test_passthrough_structs_are_all_any_and_carry_the_schema_properties(
    struct: type[msgspec.Struct], tool_name: str, fields: list[str]
) -> None:
    """The sprint-434 rule: every field `Any`, so the decode never validates; the Struct names
    exactly the properties of the unchanged schema dict."""
    assert list(struct.__struct_fields__) == fields
    assert all(hint is Any for hint in get_type_hints(struct).values())
    tool = _by_name(_new_suite())[tool_name]
    assert list(tool.schema["properties"]) == fields  # type: ignore[index]


def _client() -> _Client:
    return _Client(_RUNNING, _STATUS)


def _new_suite(
    client: _Client | None = None, tmp_path: Path | None = None, tokens: int | None = None
) -> list[Tool]:
    return [
        new.make_run_topology(client or _client()),
        new.make_run_topology_poll(client or _client()),
        new.make_inspect_record(hmac_key=_KEY, driver_context_tokens=tokens),
        new.make_list_records(tmp_path or Path("/nonexistent-436")),
        new.make_list_topologies(),
        new.make_list_applications({}),
        new.make_list_sessions(SimpleNamespace(list_all=lambda: [])),  # type: ignore[arg-type]
    ]


def _by_name(tools: list[Tool]) -> dict[str, Tool]:
    return {t.name: t for t in tools}


def test_every_maker_registers_args_type() -> None:
    expected = {
        "run_topology": RunTopologyArgs,
        "run_topology_poll": RunTopologyPollArgs,
        "inspect_record": InspectRecordArgs,
        "list_records": ListRecordsArgs,
        "list_topologies": ListTopologiesArgs,
        "list_applications": ListApplicationsArgs,
        "list_sessions": ListSessionsArgs,
    }
    suite = _by_name(_new_suite())
    assert {n: t.args_type for n, t in suite.items()} == expected


_TOOL_SURFACE = {
    "run_topology": {
        "schema": {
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
            "x-args-passthrough": True,
        },
        "describe": "run_topology(name, inputs, bundle?, baseline?, context?, await_completion?=true, timeout_seconds?=600) -> {output, child_root, run_id} on completion OR {run_id, record_root, status:'running'} when await_completion=false",
        "deterministic": False,
        "required": ["<args>"],
    },
    "run_topology_poll": {
        "schema": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "run_id": {"type": "string"}},
            "required": ["name", "run_id"],
            "x-args-passthrough": True,
        },
        "describe": "run_topology_poll(name, run_id) -> {status, record_root, output?, elapsed_seconds}",
        "deterministic": False,
        "required": ["<args>"],
    },
    "inspect_record": {
        "schema": {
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
            "x-args-passthrough": True,
        },
        "describe": "inspect_record(record, format?=summary|narrate|events|first_divergence|run_graph, filter?={kinds,seq_range,producer,application,time_range}, continue_from?) -> {format, ..., has_more?, cursor?}",
        "deterministic": False,
        "required": ["<args>"],
    },
    "list_records": {
        "schema": {
            "type": "object",
            "properties": {
                "status": {"type": "string"},
                "since_ts": {"type": "number"},
                "topology": {"type": "string"},
                "session_name": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1},
            },
            "x-args-passthrough": True,
        },
        "describe": "list_records(status?, since_ts?, topology?, session_name?, limit?=20) -> {records: [{session_id, record_root, created_at, status, name, topology}], count}",
        "deterministic": False,
        "required": [],
    },
    "list_topologies": {
        "schema": {"type": "object", "properties": {}},
        "describe": "list_topologies() -> {topologies: [<name>, ...]}",
        "deterministic": True,
        "required": [],
    },
    "list_applications": {
        "schema": {"type": "object", "properties": {}},
        "describe": "list_applications() -> {applications: [{name, description, runs, output_kind}], count}",
        "deterministic": False,
        "required": [],
    },
    "list_sessions": {
        "schema": {"type": "object", "properties": {}},
        "describe": "list_sessions() -> {live: [...], parked: [...]}",
        "deterministic": False,
        "required": [],
    },
}


def test_schema_dicts_and_model_facing_schemas_unchanged() -> None:
    """Each tool's own schema dict, description and determinism, and what `ollama_tools`,
    `required_params` and `_schema_for` show the model, are the pre-seam ones, byte for byte."""
    suite = _by_name(_new_suite())
    for name, tool in suite.items():
        pinned = _TOOL_SURFACE[name]
        assert msgspec.json.encode(tool.schema) == msgspec.json.encode(pinned["schema"]), name
        assert tool.describe == pinned["describe"], name
        assert tool.deterministic == pinned["deterministic"], name
        assert msgspec.json.encode(_schema_for(name, suite)) == msgspec.json.encode(
            pinned["schema"]
        ), name
        assert required_params(name, suite) == pinned["required"], name
    expected = [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": _TOOL_SURFACE[name]["describe"],
                "parameters": _TOOL_SURFACE[name]["schema"],
            },
        }
        for name in suite
    ]
    assert msgspec.json.encode(ollama_tools(suite)) == msgspec.json.encode(expected)


@pytest.mark.parametrize(
    ("name", "struct"),
    [
        ("list_topologies", ListTopologiesArgs),
        ("list_applications", ListApplicationsArgs),
        ("list_sessions", ListSessionsArgs),
    ],
)
def test_no_argument_structs_derive_their_schema(name: str, struct: type[msgspec.Struct]) -> None:
    tool = _by_name(_new_suite())[name]
    assert struct.__struct_fields__ == ()
    assert args_schema(struct) == tool.schema == {"type": "object", "properties": {}}
    assert msgspec.json.encode(args_schema(struct)) == msgspec.json.encode(tool.schema)


# ------------------------------------------------------------------ run_topology

_INPUTS = {"repo": "/tmp/x"}
_STARTED = {
    "running": ("ok", {"run_id": "s_1", "record_root": "/nowhere/rec", "status": "running"}),
    "finalised": (
        "ok",
        {"run_id": "s_2", "child_root": "/nowhere/rec", "status": "finalised", "output": None},
    ),
}
_RUN_CASES = [
    (
        "minimal",
        {"name": "code_review", "inputs": {"repo": "/tmp/x"}},
        None,
        [("run_topology", ("code_review", {"repo": "/tmp/x"}), {})],
    ),
    (
        "full",
        {
            "name": "code_review",
            "inputs": {"repo": "/tmp/x"},
            "bundle": "b1",
            "baseline": {"a": 1},
            "context": {"c": 2},
            "await_completion": False,
            "timeout_seconds": 12.5,
        },
        None,
        [
            (
                "run_topology",
                ("code_review", {"repo": "/tmp/x"}),
                {
                    "bundle": "b1",
                    "baseline": {"a": 1},
                    "context": {"c": 2},
                    "await_completion": False,
                    "timeout_seconds": 12.5,
                },
            )
        ],
    ),
    ("empty dict", {}, ("ValueError", "run_topology: missing required argument 'name'"), []),
    (
        "missing name",
        {"inputs": {"repo": "/tmp/x"}},
        ("ValueError", "run_topology: missing required argument 'name'"),
        [],
    ),
    (
        "missing inputs",
        {"name": "code_review"},
        ("ValueError", "run_topology: missing required argument 'inputs'"),
        [],
    ),
    (
        "name null",
        {"name": None, "inputs": {"repo": "/tmp/x"}},
        None,
        [("run_topology", ("None", {"repo": "/tmp/x"}), {})],
    ),
    (
        "name int",
        {"name": 7, "inputs": {"repo": "/tmp/x"}},
        None,
        [("run_topology", ("7", {"repo": "/tmp/x"}), {})],
    ),
    (
        "name list",
        {"name": ["a"], "inputs": {"repo": "/tmp/x"}},
        None,
        [("run_topology", ("['a']", {"repo": "/tmp/x"}), {})],
    ),
    (
        "inputs string",
        {"name": "x", "inputs": "repo=."},
        ("ValueError", "run_topology: `inputs` must be an object; got str"),
        [],
    ),
    (
        "inputs list",
        {"name": "x", "inputs": [1, 2]},
        ("ValueError", "run_topology: `inputs` must be an object; got list"),
        [],
    ),
    (
        "inputs null",
        {"name": "x", "inputs": None},
        ("ValueError", "run_topology: `inputs` must be an object; got NoneType"),
        [],
    ),
    (
        "inputs number",
        {"name": "x", "inputs": 5},
        ("ValueError", "run_topology: `inputs` must be an object; got int"),
        [],
    ),
    ("inputs empty object", {"name": "x", "inputs": {}}, None, [("run_topology", ("x", {}), {})]),
    (
        "missing both, others given",
        {"bundle": "b", "timeout_seconds": 3},
        ("ValueError", "run_topology: missing required argument 'name'"),
        [],
    ),
    (
        "bundle int",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "bundle": 7},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"bundle": "7"})],
    ),
    (
        "bundle null",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "bundle": None},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {})],
    ),
    (
        "bundle empty string",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "bundle": ""},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"bundle": ""})],
    ),
    (
        "baseline string",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "baseline": "snap"},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"baseline": "snap"})],
    ),
    (
        "baseline null",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "baseline": None},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {})],
    ),
    (
        "baseline falsy",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "baseline": {}},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"baseline": {}})],
    ),
    (
        "context list",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "context": [1]},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"context": [1]})],
    ),
    (
        "context null",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "context": None},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {})],
    ),
    (
        "await string false",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "await_completion": "false"},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"await_completion": True})],
    ),
    (
        "await null",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "await_completion": None},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"await_completion": False})],
    ),
    (
        "await zero",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "await_completion": 0},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"await_completion": False})],
    ),
    (
        "await true",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "await_completion": True},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"await_completion": True})],
    ),
    (
        "timeout stringified",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "timeout_seconds": "5"},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"timeout_seconds": 5.0})],
    ),
    (
        "timeout text",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "timeout_seconds": "soon"},
        ("ValueError", "could not convert string to float: 'soon'"),
        [],
    ),
    (
        "timeout null",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "timeout_seconds": None},
        ("TypeError", "float() argument must be a string or a real number, not 'NoneType'"),
        [],
    ),
    (
        "timeout list",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "timeout_seconds": [1]},
        ("TypeError", "float() argument must be a string or a real number, not 'list'"),
        [],
    ),
    (
        "timeout bool",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "timeout_seconds": True},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"timeout_seconds": 1.0})],
    ),
    (
        "timeout int",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "timeout_seconds": 9},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {"timeout_seconds": 9.0})],
    ),
    (
        "unknown key",
        {"name": "x", "inputs": {"repo": "/tmp/x"}, "surprise": 1},
        None,
        [("run_topology", ("x", {"repo": "/tmp/x"}), {})],
    ),
    (
        "unknown key only",
        {"surprise": 1},
        ("ValueError", "run_topology: missing required argument 'name'"),
        [],
    ),
]


@pytest.mark.parametrize("response", [_RUNNING, _FINALISED], ids=["running", "finalised"])
@pytest.mark.parametrize(
    ("label", "named", "result", "calls"), _RUN_CASES, ids=[c[0] for c in _RUN_CASES]
)
def test_run_topology_pinned(
    label: str,
    named: dict[str, Any],
    result: tuple[str, Any] | None,
    calls: list[Any],
    response: dict[str, Any],
) -> None:
    client = _Client(response, _STATUS)
    args, observed = _observe("run_topology", new.make_run_topology(client), named)
    assert args == [named]
    assert observed == (result or _STARTED[response["status"]])
    assert repr(client.calls) == repr(calls)


def test_run_topology_reads_a_real_terminal_record() -> None:
    """A finalised run's `output` is read from the record's tail."""
    record = bundled.record_path("code_review")
    assert record.exists(), f"CI record for code_review not on disk at {record}"
    response = {"run_id": "s_3", "record_root": str(record), "status": "finalised"}
    client = _Client(response, _STATUS)
    args, observed = _observe(
        "run_topology", new.make_run_topology(client), {"name": "code_review", "inputs": _INPUTS}
    )
    assert args == [{"name": "code_review", "inputs": _INPUTS}]
    assert mask_root(observed, record) == (
        "ok",
        {
            "run_id": "s_3",
            "child_root": "<root>",
            "status": "finalised",
            "output": {
                "cited_roles": ["security", "performance", "style"],
                "decision": "request-changes",
                "n_critiques": 3,
            },
        },
    )
    assert client.calls == [("run_topology", ("code_review", _INPUTS), {})]


# ------------------------------------------------------------------ run_topology_poll

_POLL_CASES = [
    (
        "full",
        {"name": "code_review", "run_id": "s_1"},
        ("ok", {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}),
        [("topology_status", ("code_review", "s_1"), {})],
    ),
    ("empty dict", {}, ("ValueError", "run_topology_poll: missing required argument 'name'"), []),
    (
        "missing name",
        {"run_id": "s_1"},
        ("ValueError", "run_topology_poll: missing required argument 'name'"),
        [],
    ),
    (
        "missing run_id",
        {"name": "code_review"},
        ("ValueError", "run_topology_poll: missing required argument 'run_id'"),
        [],
    ),
    (
        "name null",
        {"name": None, "run_id": "s_1"},
        ("ok", {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}),
        [("topology_status", ("None", "s_1"), {})],
    ),
    (
        "run_id int",
        {"name": "x", "run_id": 7},
        ("ok", {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}),
        [("topology_status", ("x", "7"), {})],
    ),
    (
        "run_id null",
        {"name": "x", "run_id": None},
        ("ok", {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}),
        [("topology_status", ("x", "None"), {})],
    ),
    (
        "run_id list",
        {"name": "x", "run_id": ["a"]},
        ("ok", {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}),
        [("topology_status", ("x", "['a']"), {})],
    ),
    (
        "name dict",
        {"name": {"a": 1}, "run_id": "s_1"},
        ("ok", {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}),
        [("topology_status", ("{'a': 1}", "s_1"), {})],
    ),
    (
        "unknown key",
        {"name": "x", "run_id": "s_1", "surprise": 1},
        ("ok", {"status": "running", "record_root": "/nowhere/rec", "elapsed_seconds": 1.5}),
        [("topology_status", ("x", "s_1"), {})],
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "result", "calls"), _POLL_CASES, ids=[c[0] for c in _POLL_CASES]
)
def test_run_topology_poll_pinned(
    label: str, named: dict[str, Any], result: tuple[str, Any], calls: list[Any]
) -> None:
    client = _Client(_RUNNING, _STATUS)
    args, observed = _observe("run_topology_poll", new.make_run_topology_poll(client), named)
    assert args == [named]
    assert observed == result
    assert repr(client.calls) == repr(calls)


# ------------------------------------------------------------------ inspect_record


@pytest.fixture(scope="module")
def record() -> Path:
    root = bundled.record_path("code_review")
    assert root.exists(), f"CI record for code_review not on disk at {root}"
    return root


_SUMMARY = (
    "ok",
    {
        "format": "summary",
        "finalised": True,
        "final_reason": None,
        "total_events": 30,
        "producers_started": 6,
        "producers_completed": 4,
        "producers_cancelled": 2,
        "producers_failed": 0,
        "input_build_failures": 0,
        "application_events": {"ModelUsage": 4, "CritiquePosted": 3, "VerdictRendered": 1},
    },
)

_RUN_GRAPH = (
    "ok",
    {
        "format": "run_graph",
        "status": "finalised",
        "final_reason": None,
        "producers": [
            {
                "kind": "reviewer-security",
                "instance": "01M8YERE7641M3KV55V76P66PT",
                "status": "completed",
                "parent": None,
                "trigger_id": "__initial__",
                "fired_seq": 1,
                "started_seq": 6,
                "ended_seq": 9,
                "emitted": ["ModelUsage", "CritiquePosted"],
            },
            {
                "kind": "reviewer-performance",
                "instance": "01M8YERE77WSNKNBNVWYMTXJQD",
                "status": "completed",
                "parent": None,
                "trigger_id": "__initial__",
                "fired_seq": 2,
                "started_seq": 10,
                "ended_seq": 13,
                "emitted": ["ModelUsage", "CritiquePosted"],
            },
            {
                "kind": "reviewer-style",
                "instance": "01M8YERE77WSNKNBNVWYMTXJQE",
                "status": "completed",
                "parent": None,
                "trigger_id": "__initial__",
                "fired_seq": 3,
                "started_seq": 14,
                "ended_seq": 18,
                "emitted": ["ModelUsage", "CritiquePosted"],
            },
            {
                "kind": "reviewer-correctness",
                "instance": "01M8YERE77WSNKNBNVWYMTXJQF",
                "status": "cancelled",
                "parent": None,
                "trigger_id": "__initial__",
                "fired_seq": 4,
                "started_seq": 19,
                "ended_seq": 26,
                "emitted": [],
            },
            {
                "kind": "reviewer-clarity",
                "instance": "01M8YERE77WSNKNBNVWYMTXJQG",
                "status": "cancelled",
                "parent": None,
                "trigger_id": "__initial__",
                "fired_seq": 5,
                "started_seq": 20,
                "ended_seq": 27,
                "emitted": [],
            },
            {
                "kind": "judge",
                "instance": "01M8YERE77WSNKNBNVWYMTXJQH",
                "status": "completed",
                "parent": "01M8YERE77WSNKNBNVWYMTXJQE",
                "trigger_id": "adjudicate",
                "fired_seq": 17,
                "started_seq": 21,
                "ended_seq": 24,
                "emitted": ["ModelUsage", "VerdictRendered"],
            },
        ],
    },
)

_NARRATE = (
    "ok",
    {
        "format": "narrate",
        "text": "NarrationLine(seq=0, kind='substrate.RunStarted', text='Run started (run_id=01M8YERE7641M3KV55V76P66PS).')\nNarrationLine(seq=1, kind='substrate.TriggerFired', text='Initial trigger starts reviewer-security.')\nNarrationLine(seq=2, kind='substrate.TriggerFired', text='Initial trigger starts reviewer-performance.')\nNarrationLine(seq=3, kind='substrate.TriggerFired', text='Initial trigger starts reviewer-style.')\nNarrationLine(seq=4, kind='substrate.TriggerFired', text='Initial trigger starts reviewer-correctness.')\nNarrationLine(seq=5, kind='substrate.TriggerFired', text='Initial trigger starts reviewer-clarity.')\nNarrationLine(seq=7, kind='ModelUsage', text='reviewer-security -> ModelUsage (completion_tokens=1, estimated=True, model=DeterministicResponder, prompt_tokens=33, wall_ms=0)')\nNarrationLine(seq=8, kind='CritiquePosted', text='reviewer-security -> CritiquePosted (line_refs=[], role=security, severity=1, summary=stub[0]:9d7d13d8a073)')\nNarrationLine(seq=11, kind='ModelUsage', text='reviewer-performance -> ModelUsage (completion_tokens=1, estimated=True, model=DeterministicResponder, prompt_tokens=33, wall_ms=0)')\nNarrationLine(seq=12, kind='CritiquePosted', text='reviewer-performance -> CritiquePosted (line_refs=[], role=performance, severity=1, summary=stub[1]:7072346e0ff7)')\nNarrationLine(seq=15, kind='ModelUsage', text='reviewer-style -> ModelUsage (completion_tokens=1, estimated=True, model=DeterministicResponder, prompt_tokens=33, wall_ms=0)')\nNarrationLine(seq=16, kind='CritiquePosted', text='reviewer-style -> CritiquePosted (line_refs=[], role=style, severity=2, summary=stub[2]:14cdfd5217cd)')\nNarrationLine(seq=17, kind='substrate.TriggerFired', text='Trigger adjudicate fired -> starts judge.')\nNarrationLine(seq=22, kind='ModelUsage', text='judge -> ModelUsage (completion_tokens=1, estimated=True, model=DeterministicResponder, prompt_tokens=31, wall_ms=0)')\nNarrationLine(seq=23, kind='VerdictRendered', text=\"judge -> VerdictRendered (cited_roles=['security', 'performance', 'style'], decision=request-changes, n_critiques=3)\")\nNarrationLine(seq=25, kind='substrate.TerminationMatched', text='Termination matched: cancel-others.')\nNarrationLine(seq=26, kind='substrate.ProducerCancelled', text='reviewer-correctness cancelled.')\nNarrationLine(seq=27, kind='substrate.ProducerCancelled', text='reviewer-clarity cancelled.')\nNarrationLine(seq=28, kind='substrate.TerminationMatched', text='Termination matched: finalise-run.')\nNarrationLine(seq=29, kind='substrate.RunFinalised', text='Run finalised.')",
    },
)

_EVENTS = (
    "ok",
    {
        "format": "events",
        "events": [
            {
                "kind": "substrate.RunStarted",
                "payload": {
                    "baseline": {},
                    "config": {
                        "admission": 1024,
                        "budget_us": 100,
                        "fsync": "Interval",
                        "hysteresis_k": 3,
                        "replay_ceiling": "3a",
                        "vocab_version": "0.4",
                    },
                    "run_id": "01M8YERE7641M3KV55V76P66PS",
                    "topology": {
                        "exports": {},
                        "initial_producers": [
                            "reviewer-security",
                            "reviewer-performance",
                            "reviewer-style",
                            "reviewer-correctness",
                            "reviewer-clarity",
                        ],
                        "policies": ["any_of(cancel_all_others,all_completed,quiescence)"],
                        "producer_kinds": [
                            {
                                "deterministic": True,
                                "fingerprint": {
                                    "author_version": None,
                                    "qualname": "_reviewer_factory.<locals>.reviewer",
                                },
                                "kind": "reviewer-security",
                                "schema_version": 1,
                                "schemas": {
                                    "CritiquePosted": {
                                        "$defs": {
                                            "CritiquePosted": {
                                                "properties": {
                                                    "line_refs": {
                                                        "default": [],
                                                        "items": {"type": "integer"},
                                                        "type": "array",
                                                    },
                                                    "role": {"type": "string"},
                                                    "severity": {"type": "integer"},
                                                    "summary": {"type": "string"},
                                                },
                                                "required": ["role", "severity", "summary"],
                                                "title": "CritiquePosted",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/CritiquePosted",
                                    },
                                    "ModelUsage": {
                                        "$defs": {
                                            "ModelUsage": {
                                                "properties": {
                                                    "completion_tokens": {"type": "integer"},
                                                    "estimated": {
                                                        "default": False,
                                                        "type": "boolean",
                                                    },
                                                    "model": {"type": "string"},
                                                    "prompt_tokens": {"type": "integer"},
                                                    "wall_ms": {"type": "integer"},
                                                },
                                                "required": [
                                                    "model",
                                                    "prompt_tokens",
                                                    "completion_tokens",
                                                    "wall_ms",
                                                ],
                                                "title": "ModelUsage",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/ModelUsage",
                                    },
                                },
                            },
                            {
                                "deterministic": True,
                                "fingerprint": {
                                    "author_version": None,
                                    "qualname": "_reviewer_factory.<locals>.reviewer",
                                },
                                "kind": "reviewer-performance",
                                "schema_version": 1,
                                "schemas": {
                                    "CritiquePosted": {
                                        "$defs": {
                                            "CritiquePosted": {
                                                "properties": {
                                                    "line_refs": {
                                                        "default": [],
                                                        "items": {"type": "integer"},
                                                        "type": "array",
                                                    },
                                                    "role": {"type": "string"},
                                                    "severity": {"type": "integer"},
                                                    "summary": {"type": "string"},
                                                },
                                                "required": ["role", "severity", "summary"],
                                                "title": "CritiquePosted",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/CritiquePosted",
                                    },
                                    "ModelUsage": {
                                        "$defs": {
                                            "ModelUsage": {
                                                "properties": {
                                                    "completion_tokens": {"type": "integer"},
                                                    "estimated": {
                                                        "default": False,
                                                        "type": "boolean",
                                                    },
                                                    "model": {"type": "string"},
                                                    "prompt_tokens": {"type": "integer"},
                                                    "wall_ms": {"type": "integer"},
                                                },
                                                "required": [
                                                    "model",
                                                    "prompt_tokens",
                                                    "completion_tokens",
                                                    "wall_ms",
                                                ],
                                                "title": "ModelUsage",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/ModelUsage",
                                    },
                                },
                            },
                            {
                                "deterministic": True,
                                "fingerprint": {
                                    "author_version": None,
                                    "qualname": "_reviewer_factory.<locals>.reviewer",
                                },
                                "kind": "reviewer-style",
                                "schema_version": 1,
                                "schemas": {
                                    "CritiquePosted": {
                                        "$defs": {
                                            "CritiquePosted": {
                                                "properties": {
                                                    "line_refs": {
                                                        "default": [],
                                                        "items": {"type": "integer"},
                                                        "type": "array",
                                                    },
                                                    "role": {"type": "string"},
                                                    "severity": {"type": "integer"},
                                                    "summary": {"type": "string"},
                                                },
                                                "required": ["role", "severity", "summary"],
                                                "title": "CritiquePosted",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/CritiquePosted",
                                    },
                                    "ModelUsage": {
                                        "$defs": {
                                            "ModelUsage": {
                                                "properties": {
                                                    "completion_tokens": {"type": "integer"},
                                                    "estimated": {
                                                        "default": False,
                                                        "type": "boolean",
                                                    },
                                                    "model": {"type": "string"},
                                                    "prompt_tokens": {"type": "integer"},
                                                    "wall_ms": {"type": "integer"},
                                                },
                                                "required": [
                                                    "model",
                                                    "prompt_tokens",
                                                    "completion_tokens",
                                                    "wall_ms",
                                                ],
                                                "title": "ModelUsage",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/ModelUsage",
                                    },
                                },
                            },
                            {
                                "deterministic": True,
                                "fingerprint": {
                                    "author_version": None,
                                    "qualname": "_reviewer_factory.<locals>.reviewer",
                                },
                                "kind": "reviewer-correctness",
                                "schema_version": 1,
                                "schemas": {
                                    "CritiquePosted": {
                                        "$defs": {
                                            "CritiquePosted": {
                                                "properties": {
                                                    "line_refs": {
                                                        "default": [],
                                                        "items": {"type": "integer"},
                                                        "type": "array",
                                                    },
                                                    "role": {"type": "string"},
                                                    "severity": {"type": "integer"},
                                                    "summary": {"type": "string"},
                                                },
                                                "required": ["role", "severity", "summary"],
                                                "title": "CritiquePosted",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/CritiquePosted",
                                    },
                                    "ModelUsage": {
                                        "$defs": {
                                            "ModelUsage": {
                                                "properties": {
                                                    "completion_tokens": {"type": "integer"},
                                                    "estimated": {
                                                        "default": False,
                                                        "type": "boolean",
                                                    },
                                                    "model": {"type": "string"},
                                                    "prompt_tokens": {"type": "integer"},
                                                    "wall_ms": {"type": "integer"},
                                                },
                                                "required": [
                                                    "model",
                                                    "prompt_tokens",
                                                    "completion_tokens",
                                                    "wall_ms",
                                                ],
                                                "title": "ModelUsage",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/ModelUsage",
                                    },
                                },
                            },
                            {
                                "deterministic": True,
                                "fingerprint": {
                                    "author_version": None,
                                    "qualname": "_reviewer_factory.<locals>.reviewer",
                                },
                                "kind": "reviewer-clarity",
                                "schema_version": 1,
                                "schemas": {
                                    "CritiquePosted": {
                                        "$defs": {
                                            "CritiquePosted": {
                                                "properties": {
                                                    "line_refs": {
                                                        "default": [],
                                                        "items": {"type": "integer"},
                                                        "type": "array",
                                                    },
                                                    "role": {"type": "string"},
                                                    "severity": {"type": "integer"},
                                                    "summary": {"type": "string"},
                                                },
                                                "required": ["role", "severity", "summary"],
                                                "title": "CritiquePosted",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/CritiquePosted",
                                    },
                                    "ModelUsage": {
                                        "$defs": {
                                            "ModelUsage": {
                                                "properties": {
                                                    "completion_tokens": {"type": "integer"},
                                                    "estimated": {
                                                        "default": False,
                                                        "type": "boolean",
                                                    },
                                                    "model": {"type": "string"},
                                                    "prompt_tokens": {"type": "integer"},
                                                    "wall_ms": {"type": "integer"},
                                                },
                                                "required": [
                                                    "model",
                                                    "prompt_tokens",
                                                    "completion_tokens",
                                                    "wall_ms",
                                                ],
                                                "title": "ModelUsage",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/ModelUsage",
                                    },
                                },
                            },
                            {
                                "deterministic": True,
                                "fingerprint": {
                                    "author_version": None,
                                    "qualname": "_judge_factory.<locals>.judge",
                                },
                                "kind": "judge",
                                "schema_version": 1,
                                "schemas": {
                                    "ModelUsage": {
                                        "$defs": {
                                            "ModelUsage": {
                                                "properties": {
                                                    "completion_tokens": {"type": "integer"},
                                                    "estimated": {
                                                        "default": False,
                                                        "type": "boolean",
                                                    },
                                                    "model": {"type": "string"},
                                                    "prompt_tokens": {"type": "integer"},
                                                    "wall_ms": {"type": "integer"},
                                                },
                                                "required": [
                                                    "model",
                                                    "prompt_tokens",
                                                    "completion_tokens",
                                                    "wall_ms",
                                                ],
                                                "title": "ModelUsage",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/ModelUsage",
                                    },
                                    "VerdictRendered": {
                                        "$defs": {
                                            "VerdictRendered": {
                                                "properties": {
                                                    "cited_roles": {
                                                        "items": {"type": "string"},
                                                        "type": "array",
                                                    },
                                                    "decision": {"type": "string"},
                                                    "n_critiques": {"type": "integer"},
                                                },
                                                "required": [
                                                    "decision",
                                                    "cited_roles",
                                                    "n_critiques",
                                                ],
                                                "title": "VerdictRendered",
                                                "type": "object",
                                            }
                                        },
                                        "$ref": "#/$defs/VerdictRendered",
                                    },
                                },
                            },
                        ],
                        "routes": [],
                        "triggers": [
                            {
                                "firing_policy": "Once",
                                "id": "adjudicate",
                                "starts": "judge",
                                "subscription": ["CritiquePosted"],
                            }
                        ],
                        "views": ["critiques"],
                    },
                },
                "producer": None,
                "schema": "substrate.RunStarted@1",
                "seq": 0,
                "t": 1796318443.750647,
            }
        ],
        "has_more": True,
    },
)

_INSPECT_CASES = [
    ("summary default", {"record": "<root>"}, _SUMMARY),
    ("summary", {"record": "<root>", "format": "summary"}, _SUMMARY),
    ("run_graph", {"record": "<root>", "format": "run_graph"}, _RUN_GRAPH),
    ("narrate", {"record": "<root>", "format": "narrate"}, _NARRATE),
    ("events", {"record": "<root>", "format": "events"}, _EVENTS),
    (
        "events kinds",
        {"record": "<root>", "format": "events", "filter": {"kinds": ["Verdict"]}},
        ("ok", {"format": "events", "events": [], "has_more": False}),
    ),
    (
        "events seq_range",
        {"record": "<root>", "format": "events", "filter": {"seq_range": [0, 3]}},
        _EVENTS,
    ),
    (
        "events producer",
        {"record": "<root>", "format": "events", "filter": {"producer": "x"}},
        ("ok", {"format": "events", "events": [], "has_more": False}),
    ),
    (
        "events application",
        {"record": "<root>", "format": "events", "filter": {"application": "zz"}},
        ("ok", {"format": "events", "events": [], "has_more": False}),
    ),
    (
        "events time_range",
        {"record": "<root>", "format": "events", "filter": {"time_range": [0, 1000000000000.0]}},
        _EVENTS,
    ),
    ("events limit", {"record": "<root>", "format": "events", "limit": 2}, _EVENTS),
    ("limit stringified", {"record": "<root>", "format": "events", "limit": "2"}, _EVENTS),
    (
        "limit zero",
        {"record": "<root>", "format": "events", "limit": 0},
        ("ValueError", "limit must be >= 1 (got 0); omit it for 1000000000"),
    ),
    (
        "limit text",
        {"record": "<root>", "format": "events", "limit": "many"},
        ("ValueError", "limit must be a whole number >= 1 (got 'many'); omit it for 1000000000"),
    ),
    ("limit null", {"record": "<root>", "format": "events", "limit": None}, _EVENTS),
    ("limit bool", {"record": "<root>", "format": "events", "limit": True}, _EVENTS),
    (
        "limit negative",
        {"record": "<root>", "format": "events", "limit": -3},
        ("ValueError", "limit must be >= 1 (got -3); omit it for 1000000000"),
    ),
    (
        "first_divergence no compare",
        {"record": "<root>", "format": "first_divergence"},
        ("ValueError", "inspect_record: format='first_divergence' requires `compare_record`"),
    ),
    (
        "first_divergence same",
        {"record": "<root>", "format": "first_divergence", "compare_record": "<root>"},
        ("ok", {"format": "first_divergence", "diverged": False}),
    ),
    (
        "first_divergence null compare",
        {"record": "<root>", "format": "first_divergence", "compare_record": None},
        ("ValueError", "inspect_record: format='first_divergence' requires `compare_record`"),
    ),
    (
        "first_divergence empty compare",
        {"record": "<root>", "format": "first_divergence", "compare_record": ""},
        ("ValueError", "inspect_record: format='first_divergence' requires `compare_record`"),
    ),
    (
        "first_divergence int compare",
        {"record": "<root>", "format": "first_divergence", "compare_record": 5},
        (
            "ok",
            {
                "format": "first_divergence",
                "diverged": True,
                "seq": 0,
                "index": 0,
                "kind_a": "substrate.RunStarted",
                "kind_b": None,
            },
        ),
    ),
    (
        "format bogus",
        {"record": "<root>", "format": "bogus"},
        ("ValueError", "inspect_record: unknown format 'bogus'"),
    ),
    (
        "format null",
        {"record": "<root>", "format": None},
        ("ValueError", "inspect_record: unknown format 'None'"),
    ),
    (
        "format int",
        {"record": "<root>", "format": 3},
        ("ValueError", "inspect_record: unknown format '3'"),
    ),
    (
        "filter string",
        {"record": "<root>", "filter": "kinds"},
        ("ValueError", "inspect_record: `filter` must be an object"),
    ),
    (
        "filter list",
        {"record": "<root>", "filter": [1]},
        ("ValueError", "inspect_record: `filter` must be an object"),
    ),
    ("filter empty list", {"record": "<root>", "filter": []}, _SUMMARY),
    ("filter null", {"record": "<root>", "format": "events", "filter": None}, _EVENTS),
    (
        "filter number",
        {"record": "<root>", "filter": 5},
        ("ValueError", "inspect_record: `filter` must be an object"),
    ),
    ("empty dict", {}, ("ValueError", "inspect_record: missing required argument 'record'")),
    (
        "missing record, format given",
        {"format": "events"},
        ("ValueError", "inspect_record: missing required argument 'record'"),
    ),
    ("record null", {"record": None}, ("ValueError", "inspect_record: no record at None")),
    ("record int", {"record": 5}, ("ValueError", "inspect_record: no record at 5")),
    ("record list", {"record": ["a"]}, ("ValueError", "inspect_record: no record at ['a']")),
    (
        "record absent path",
        {"record": "/nonexistent-436/nothing"},
        ("ValueError", "inspect_record: no record at /nonexistent-436/nothing"),
    ),
    (
        "record is a file",
        {"record": __file__},
        ("ValueError", f"inspect_record: no record at {__file__}"),
    ),
    (
        "continue_from tampered",
        {"record": "<root>", "continue_from": "not-a-cursor"},
        ("ok", {"ok": False, "error": "inspect_record: invalid cursor"}),
    ),
    (
        "continue_from tampered, no record",
        {"continue_from": "AAAA"},
        ("ok", {"ok": False, "error": "inspect_record: invalid cursor"}),
    ),
    (
        "continue_from int",
        {"record": "<root>", "continue_from": 5},
        ("ok", {"ok": False, "error": "inspect_record: invalid cursor"}),
    ),
    ("continue_from null", {"record": "<root>", "continue_from": None}, _SUMMARY),
    (
        "continue_from empty",
        {"record": "<root>", "continue_from": ""},
        ("ok", {"ok": False, "error": "inspect_record: invalid cursor"}),
    ),
    ("unknown key", {"record": "<root>", "surprise": 1}, _SUMMARY),
]


@pytest.mark.parametrize(
    ("label", "named", "result"), _INSPECT_CASES, ids=[c[0] for c in _INSPECT_CASES]
)
def test_inspect_record_pinned(
    record: Path, label: str, named: dict[str, Any], result: tuple[str, Any]
) -> None:
    tool = new.make_inspect_record(hmac_key=_KEY, driver_context_tokens=None)
    args, observed = _observe("inspect_record", tool, at_root(named, record))
    assert mask_root(args, record) == [named]
    kind, value = observed
    if kind == "ok" and "cursor" in value:
        value = dict(value)
        assert isinstance(value.pop("cursor"), str)
    assert mask_root((kind, value), record) == result


def test_inspect_record_pagination_chain(record: Path) -> None:
    """A low token budget forces pagination: each page holds one event, and the cursor a page
    carries is accepted by the next call."""
    tool = new.make_inspect_record(hmac_key=_KEY, driver_context_tokens=200)
    named: dict[str, Any] = {"record": str(record), "format": "events"}
    seqs: list[list[int]] = []
    while len(seqs) < 50:
        _, observed = _observe("inspect_record", tool, named)
        assert observed[0] == "ok"
        page = observed[1]
        seqs.append([e["seq"] for e in page["events"]])
        if not page.get("has_more"):
            break
        named = {"record": str(record), "format": "events", "continue_from": page["cursor"]}
        _, resumed = _observe("inspect_record", tool, {"continue_from": page["cursor"]})
        assert resumed == _SUMMARY
    assert seqs == [[n] for n in range(30)]


# ------------------------------------------------------------------ list_records


def _sessions(tmp_path: Path) -> Path:
    root = tmp_path / "sessions"
    root.mkdir()
    for idx, (status, name, topo) in enumerate(
        [
            ("parked", "alpha", "game_of_life"),
            ("ended", "beta", "code_review"),
            ("parked", "gamma", "code_review"),
            ("running", "delta", None),
        ]
    ):
        d = root / f"s_{idx}"
        d.mkdir()
        manifest: dict[str, Any] = {
            "session_id": d.name,
            "status": status,
            "name": name,
            "created_at": 1000.0 + idx * 10,
        }
        if topo is not None:
            manifest["topology"] = topo
        (d / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (root / "s_bad").mkdir()
    (root / "s_bad" / "manifest.json").write_text("{not json", encoding="utf-8")
    (root / "loose-file").write_text("x", encoding="utf-8")
    return root


_LIST_RECORDS_CASES = [
    (
        "empty dict",
        {},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 4,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "status",
        {"status": "parked"},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "status int",
        {"status": 5},
        ("ok", {"records": [], "count": 0, "generated_at": 1700000000.0}),
    ),
    (
        "status null",
        {"status": None},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 4,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "status list",
        {"status": ["parked"]},
        ("ok", {"records": [], "count": 0, "generated_at": 1700000000.0}),
    ),
    (
        "since_ts",
        {"since_ts": 1015},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "since_ts stringified",
        {"since_ts": "1015"},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "since_ts text",
        {"since_ts": "later"},
        ("ValueError", "could not convert string to float: 'later'"),
    ),
    (
        "since_ts null",
        {"since_ts": None},
        ("TypeError", "float() argument must be a string or a real number, not 'NoneType'"),
    ),
    (
        "since_ts list",
        {"since_ts": [1]},
        ("TypeError", "float() argument must be a string or a real number, not 'list'"),
    ),
    (
        "since_ts bool",
        {"since_ts": True},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 4,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "topology",
        {"topology": "code_review"},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "topology null",
        {"topology": None},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 4,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "topology int",
        {"topology": 3},
        ("ok", {"records": [], "count": 0, "generated_at": 1700000000.0}),
    ),
    (
        "session_name",
        {"session_name": "alpha"},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    }
                ],
                "count": 1,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "session_name null",
        {"session_name": None},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 4,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "limit",
        {"limit": 2},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "limit stringified",
        {"limit": "2"},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    ("limit zero", {"limit": 0}, ("ValueError", "limit must be >= 1 (got 0); omit it for 20")),
    (
        "limit negative",
        {"limit": -1},
        ("ValueError", "limit must be >= 1 (got -1); omit it for 20"),
    ),
    (
        "limit text",
        {"limit": "lots"},
        ("ValueError", "limit must be a whole number >= 1 (got 'lots'); omit it for 20"),
    ),
    (
        "limit null",
        {"limit": None},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 4,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "limit bool",
        {"limit": True},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    }
                ],
                "count": 1,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "limit float",
        {"limit": 2.5},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "all filters",
        {"status": "parked", "since_ts": 0, "topology": "code_review", "limit": 5},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    }
                ],
                "count": 1,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "unknown key",
        {"status": "parked", "surprise": 1},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 2,
                "generated_at": 1700000000.0,
            },
        ),
    ),
    (
        "unknown key only",
        {"surprise": 1},
        (
            "ok",
            {
                "records": [
                    {
                        "session_id": "s_3",
                        "record_root": "<root>/s_3",
                        "created_at": 1030.0,
                        "status": "running",
                        "name": "delta",
                        "topology": None,
                    },
                    {
                        "session_id": "s_2",
                        "record_root": "<root>/s_2",
                        "created_at": 1020.0,
                        "status": "parked",
                        "name": "gamma",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_1",
                        "record_root": "<root>/s_1",
                        "created_at": 1010.0,
                        "status": "ended",
                        "name": "beta",
                        "topology": "code_review",
                    },
                    {
                        "session_id": "s_0",
                        "record_root": "<root>/s_0",
                        "created_at": 1000.0,
                        "status": "parked",
                        "name": "alpha",
                        "topology": "game_of_life",
                    },
                ],
                "count": 4,
                "generated_at": 1700000000.0,
            },
        ),
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "result"),
    _LIST_RECORDS_CASES,
    ids=[c[0] for c in _LIST_RECORDS_CASES],
)
def test_list_records_pinned(
    label: str,
    named: dict[str, Any],
    result: tuple[str, Any],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(time, "time", lambda: 1_700_000_000.0)
    root = _sessions(tmp_path)
    args, observed = _observe("list_records", new.make_list_records(root), named)
    assert args == [named]
    assert mask_root(observed, root) == result


def test_list_records_missing_root_and_bare_list(tmp_path: Path) -> None:
    gone = tmp_path / "gone"
    args, observed = _observe("list_records", new.make_list_records(gone), {"limit": 3})
    assert args == [{"limit": 3}]
    assert observed == ("ok", {"records": [], "count": 0})
    root = _sessions(tmp_path)
    out = run_decoded(new.make_list_records(root), [])
    assert [r["session_id"] for r in out["records"]] == ["s_3", "s_2", "s_1", "s_0"]


# ------------------------------------------------------------------ the no-argument list tools


def _specs() -> dict[str, Any]:
    return {
        "a": SimpleNamespace(name="a", description="first", runs="r1", output_kind="Verdict"),
        "b": SimpleNamespace(name="b", description="second", runs="r2", output_kind="Solved"),
    }


def _registry() -> Any:
    def m(sid: str, status: str) -> Any:
        return SimpleNamespace(
            session_id=sid, name=f"n_{sid}", driver="ollama", workspace=f"/w/{sid}", status=status
        )

    return SimpleNamespace(
        list_all=lambda: [m("s1", "running"), m("s2", "parked"), m("s3", "ended"), m("s4", "weird")]
    )


_NO_ARG_NAMED: list[tuple[str, dict[str, Any]]] = [
    ("no arguments", {}),
    ("a stray argument", {"surprise": 1}),
    ("several stray arguments", {"a": 1, "b": [2], "c": None}),
]


_NO_ARG_RESULTS = {
    "list_applications": (
        "ok",
        {
            "applications": [
                {"name": "a", "description": "first", "runs": "r1", "output_kind": "Verdict"},
                {"name": "b", "description": "second", "runs": "r2", "output_kind": "Solved"},
            ],
            "count": 2,
        },
    ),
    "list_sessions": (
        "ok",
        {
            "live": [
                {"session_id": "s1", "name": "n_s1", "driver": "ollama", "workspace": "/w/s1"}
            ],
            "parked": [
                {"session_id": "s2", "name": "n_s2", "driver": "ollama", "workspace": "/w/s2"}
            ],
        },
    ),
}


@pytest.mark.parametrize(("label", "named"), _NO_ARG_NAMED, ids=[c[0] for c in _NO_ARG_NAMED])
@pytest.mark.parametrize("name", ["list_topologies", "list_applications", "list_sessions"])
def test_no_argument_list_tools_pinned(name: str, label: str, named: dict[str, Any]) -> None:
    makers = {
        "list_topologies": new.make_list_topologies,
        "list_applications": lambda: new.make_list_applications(_specs()),
        "list_sessions": lambda: new.make_list_sessions(_registry()),
    }
    args, observed = _observe(name, makers[name](), named)
    assert args == []
    if name == "list_topologies":
        kind, value = observed
        assert kind == "ok" and list(value) == ["topologies"]
        assert value["topologies"] == sorted(value["topologies"])
        assert "code_review" in value["topologies"]
    else:
        assert observed == _NO_ARG_RESULTS[name]


def test_no_argument_list_tools_results_are_nonempty() -> None:
    """The comparison above is not between two empty results."""
    apps = run_decoded(new.make_list_applications(_specs()), [])
    assert apps["count"] == 2
    sessions = run_decoded(new.make_list_sessions(_registry()), [])
    assert [e["session_id"] for e in sessions["live"]] == ["s1"]
    assert [e["session_id"] for e in sessions["parked"]] == ["s2"]
    assert run_decoded(new.make_list_topologies(), [])["topologies"]


# ------------------------------------------------------------------ a non-dict argument


@pytest.mark.parametrize(
    "raw", ["5", "[1, 2]", "null", "not json", 5, ["a"]], ids=lambda r: repr(r)
)
@pytest.mark.parametrize(
    "name", ["run_topology", "run_topology_poll", "inspect_record", "list_records"]
)
def test_a_non_dict_argument_never_reaches_a_body(name: str, raw: Any) -> None:
    """The loop only builds a passthrough call from a named dict: a non-dict `arguments` is no
    tool call (a final answer), so the bodies' former
    `expects one dict argument` guard has no loop-reachable input."""
    message = {"tool_calls": [{"function": {"name": name, "arguments": raw}}], "content": "hi"}
    assert parse_tool_call(message, _by_name(_new_suite())) == ("answer", "hi")
