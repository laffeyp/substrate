# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 436 — the substrate_tools makers read typed args.

`run_topology`, `run_topology_poll`, `inspect_record` and `list_records` are passthrough tools
(their schemas carry `x-args-passthrough`): each gets an all-`Any` Struct, the body keeps its
validation and error text, and the schema dict is unchanged. `list_topologies`,
`list_applications` and `list_sessions` take no arguments and get an empty Struct whose
`arguments_schema` equals the schema.

For each tool the tables pin what the pre-seam body produced: the recorded `ToolCall.args` from
`parse_tool_call`, the body outcome (the decoded result, or the exception type and text), and every
call the body made to the stubbed `DaemonClient`. The passthrough tools run wrong-shape inputs (a
missing required key, a wrong-typed `inputs`, stringified numbers, nulls, unknown keys) so a
strictly typed field, the class sprint 434's first pass broke, shows as a difference from the pinned
outcome.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any, get_type_hints

import msgspec
import pytest

from substrate import topologies as bundled
from substrate.topologies.tool_loop import substrate_tools as new
from substrate.agents.tools import record_tools
from substrate.agents.tools.record_tools import InspectRecordArgs
from substrate.topologies.tool_loop.substrate_tools import (
    ListApplicationsArgs,
    ListRecordsArgs,
    ListSessionsArgs,
    ListTopologiesArgs,
    RunTopologyArgs,
    RunTopologyPollArgs,
)
from substrate.agents.tools.tool import Tool
from substrate.agents.tools.tool_arguments import (
    arguments_schema,
    ollama_tools,
    parse_tool_call,
    required_parameters,
    schema_for,
)
from substrate.agents.testing.tool_arguments import outcome, run_decoded
from tests.support.tool_bytes import at_root, mask_root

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
    kind, (called, arguments) = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == name
    return list(arguments)


def _observe(name: str, tool: Tool, named: dict[str, Any]) -> tuple[list[Any], tuple[str, Any]]:
    """The recorded list for `named` and the body outcome: `("ok", the decoded result)` or the
    exception type and text. The decode does not mutate the record."""
    arguments = _calls(name, named, {name: tool})
    before = msgspec.json.encode(arguments)
    kind, text = outcome(lambda a: run_decoded(tool, a), list(arguments))
    assert msgspec.json.encode(arguments) == before, named
    return arguments, ((kind, json.loads(text)) if kind == "ok" else (kind, text))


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
        record_tools.make_inspect_record(hmac_key=_KEY, driver_context_tokens=tokens),
        new.make_list_records(tmp_path or Path("/nonexistent-436")),
        new.make_list_topologies(),
        new.make_list_applications({}),
        new.make_list_sessions(SimpleNamespace(list_all=lambda: [])),  # type: ignore[arg-type]
    ]


def _by_name(tools: list[Tool]) -> dict[str, Tool]:
    return {t.name: t for t in tools}


def test_every_maker_registers_arguments_type() -> None:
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


_TABLES = json.loads(
    (Path(__file__).resolve().parents[2] / "fixtures" / "tool_args" / "substrate_tools.json")
    .read_text(encoding="utf-8")
    .replace("<this file>", str(Path(__file__)))
)


def _pair(value: Any) -> tuple[Any, ...] | None:
    return None if value is None else tuple(value)


def _client_calls(value: Any) -> list[tuple[Any, ...]]:
    return [(name, tuple(call_arguments), keywords) for name, call_arguments, keywords in value]


def _rows(key: str, **convert: Callable[[Any], Any]) -> list[tuple[Any, ...]]:
    return [
        tuple(convert[field](value) if field in convert else value for field, value in case.items())
        for case in _TABLES[key]
    ]


_TOOL_SURFACE = _TABLES["tool_surface"]


def test_schema_dicts_and_model_facing_schemas_unchanged() -> None:
    """Each tool's own schema dict, description and determinism, and what `ollama_tools`,
    `required_parameters` and `schema_for` show the model, are the pre-seam ones, byte for byte."""
    suite = _by_name(_new_suite())
    for name, tool in suite.items():
        pinned = _TOOL_SURFACE[name]
        assert msgspec.json.encode(tool.schema) == msgspec.json.encode(pinned["schema"]), name
        assert tool.describe == pinned["describe"], name
        assert tool.deterministic == pinned["deterministic"], name
        assert msgspec.json.encode(schema_for(name, suite)) == msgspec.json.encode(
            pinned["schema"]
        ), name
        assert required_parameters(name, suite) == pinned["required"], name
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
    assert arguments_schema(struct) == tool.schema == {"type": "object", "properties": {}}
    assert msgspec.json.encode(arguments_schema(struct)) == msgspec.json.encode(tool.schema)


# ------------------------------------------------------------------ run_topology

_INPUTS = {"repo": "/tmp/x"}
_STARTED = {status: _pair(result) for status, result in _TABLES["started"].items()}
_RUN_CASES = _rows("run_cases", result=_pair, calls=_client_calls)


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
    arguments, observed = _observe("run_topology", new.make_run_topology(client), named)
    assert arguments == [named]
    assert observed == (result or _STARTED[response["status"]])
    assert repr(client.calls) == repr(calls)


def test_run_topology_reads_a_real_terminal_record() -> None:
    """A finalised run's `output` is read from the record's tail."""
    record = bundled.record_path("code_review")
    assert record.exists(), f"CI record for code_review not on disk at {record}"
    response = {"run_id": "s_3", "record_root": str(record), "status": "finalised"}
    client = _Client(response, _STATUS)
    arguments, observed = _observe(
        "run_topology", new.make_run_topology(client), {"name": "code_review", "inputs": _INPUTS}
    )
    assert arguments == [{"name": "code_review", "inputs": _INPUTS}]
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

_POLL_CASES = _rows("poll_cases", result=_pair, calls=_client_calls)


@pytest.mark.parametrize(
    ("label", "named", "result", "calls"), _POLL_CASES, ids=[c[0] for c in _POLL_CASES]
)
def test_run_topology_poll_pinned(
    label: str, named: dict[str, Any], result: tuple[str, Any], calls: list[Any]
) -> None:
    client = _Client(_RUNNING, _STATUS)
    arguments, observed = _observe("run_topology_poll", new.make_run_topology_poll(client), named)
    assert arguments == [named]
    assert observed == result
    assert repr(client.calls) == repr(calls)


# ------------------------------------------------------------------ inspect_record


@pytest.fixture(scope="module")
def record() -> Path:
    root = bundled.record_path("code_review")
    assert root.exists(), f"CI record for code_review not on disk at {root}"
    return root


_INSPECT_RESULTS = {name: _pair(result) for name, result in _TABLES["inspect_results"].items()}


_INSPECT_CASES = _rows(
    "inspect_cases",
    result=lambda result: _pair(
        _TABLES["inspect_results"][result] if isinstance(result, str) else result
    ),
)


@pytest.mark.parametrize(
    ("label", "named", "result"), _INSPECT_CASES, ids=[c[0] for c in _INSPECT_CASES]
)
def test_inspect_record_pinned(
    record: Path, label: str, named: dict[str, Any], result: tuple[str, Any]
) -> None:
    tool = record_tools.make_inspect_record(hmac_key=_KEY, driver_context_tokens=None)
    arguments, observed = _observe("inspect_record", tool, at_root(named, record))
    assert mask_root(arguments, record) == [named]
    kind, value = observed
    if kind == "ok" and "cursor" in value:
        value = dict(value)
        assert isinstance(value.pop("cursor"), str)
    assert mask_root((kind, value), record) == result


def test_inspect_record_pagination_chain(record: Path) -> None:
    """A low token budget forces pagination: each page holds one event, and the cursor a page
    carries gets the next page, with the record and format named or not."""
    tool = record_tools.make_inspect_record(hmac_key=_KEY, driver_context_tokens=200)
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
        assert resumed == _observe("inspect_record", tool, named)[1]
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


_LIST_RECORDS_CASES = _rows("list_records_cases", result=_pair)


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
    arguments, observed = _observe("list_records", new.make_list_records(root), named)
    assert arguments == [named]
    assert mask_root(observed, root) == result


def test_list_records_missing_root_and_bare_list(tmp_path: Path) -> None:
    gone = tmp_path / "gone"
    arguments, observed = _observe("list_records", new.make_list_records(gone), {"limit": 3})
    assert arguments == [{"limit": 3}]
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
    def m(session_id: str, status: str) -> Any:
        return SimpleNamespace(
            session_id=session_id,
            name=f"n_{session_id}",
            driver="ollama",
            workspace=f"/w/{session_id}",
            status=status,
        )

    return SimpleNamespace(
        list_all=lambda: [m("s1", "running"), m("s2", "parked"), m("s3", "ended"), m("s4", "weird")]
    )


_NO_ARGUMENT_NAMED = _rows("no_argument_named")


_NO_ARGUMENT_RESULTS = {
    name: _pair(result) for name, result in _TABLES["no_argument_results"].items()
}


@pytest.mark.parametrize(
    ("label", "named"), _NO_ARGUMENT_NAMED, ids=[c[0] for c in _NO_ARGUMENT_NAMED]
)
@pytest.mark.parametrize("name", ["list_topologies", "list_applications", "list_sessions"])
def test_no_argument_list_tools_pinned(name: str, label: str, named: dict[str, Any]) -> None:
    makers = {
        "list_topologies": new.make_list_topologies,
        "list_applications": lambda: new.make_list_applications(_specs()),
        "list_sessions": lambda: new.make_list_sessions(_registry()),
    }
    arguments, observed = _observe(name, makers[name](), named)
    assert arguments == []
    if name == "list_topologies":
        kind, value = observed
        assert kind == "ok" and list(value) == ["topologies"]
        assert value["topologies"] == sorted(value["topologies"])
        assert "code_review" in value["topologies"]
    else:
        assert observed == _NO_ARGUMENT_RESULTS[name]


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
