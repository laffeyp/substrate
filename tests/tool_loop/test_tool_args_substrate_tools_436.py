# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 436 — the substrate_tools makers read typed args.

`run_topology`, `run_topology_poll`, `inspect_record` and `list_records` are passthrough tools
(their schemas carry `x-args-passthrough`): each gets an all-`Any` Struct, the body keeps its
validation and error text, and the schema dict is unchanged. `list_topologies`,
`list_applications` and `list_sessions` take no arguments and get an empty Struct whose
`args_schema` equals the schema.

Each tool is compared old-vs-new against a verbatim pre-seam copy
(`tests/support/substrate_tools_pre_seam_436.py`): the recorded `ToolCall.args` from
`parse_tool_call`, the body outcome (the encoded result, or the exception type and text), and every
call the body made to the stubbed `DaemonClient`. The passthrough tools run wrong-shape inputs (a
missing required key, a wrong-typed `inputs`, stringified numbers, nulls, unknown keys) so a strictly
typed field, the class sprint 434's first pass broke, shows as a byte difference.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any, get_type_hints

import msgspec
import pytest

from substrate.topologies import bundled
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
from substrate.topologies.tool_loop.tools import (
    Tool,
    _schema_for,
    args_schema,
    ollama_tools,
    parse_tool_call,
    required_params,
)
from tests.support import substrate_tools_pre_seam_436 as old
from tests.support.tool_bytes import outcome, run_decoded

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


def _compare(
    name: str,
    old_tool: Tool,
    new_tool: Tool,
    named: dict[str, Any],
    old_calls: list[Any] | None = None,
    new_calls: list[Any] | None = None,
) -> tuple[str, str]:
    """The recorded list is byte-identical; the body outcome and the daemon calls are identical."""
    old_args = _calls(name, named, {name: old_tool})
    new_args = _calls(name, named, {name: new_tool})
    assert msgspec.json.encode(old_args) == msgspec.json.encode(new_args), named
    before = msgspec.json.encode(new_args)
    old_out = outcome(old_tool.run, list(old_args))
    new_out = outcome(lambda a: run_decoded(new_tool, a), list(new_args))
    assert new_out == old_out, (named, old_out, new_out)
    assert msgspec.json.encode(new_args) == before, named  # the decode did not mutate the record
    if old_calls is not None and new_calls is not None:
        assert repr(new_calls) == repr(old_calls), (named, old_calls, new_calls)
    return new_out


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
    old_tool = _by_name(_old_suite())[tool_name]
    assert list(old_tool.schema["properties"]) == fields  # type: ignore[index]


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


def _old_suite() -> list[Tool]:
    return [
        old.make_run_topology(_client()),
        old.make_run_topology_poll(_client()),
        old.make_inspect_record(hmac_key=_KEY),
        old.make_list_records(Path("/nonexistent-436")),
        old.make_list_topologies(),
        old.make_list_applications({}),
        old.make_list_sessions(SimpleNamespace(list_all=lambda: [])),  # type: ignore[arg-type]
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
    assert all(t.args_type is None for t in _old_suite())


def test_schema_dicts_and_model_facing_schemas_unchanged() -> None:
    """Each tool's own schema dict and what `ollama_tools`, `required_params` and
    `_schema_for` show the model equal the pre-seam suite's, byte for byte."""
    new_suite, old_suite = _by_name(_new_suite()), _by_name(_old_suite())
    for name, tool in new_suite.items():
        assert msgspec.json.encode(tool.schema) == msgspec.json.encode(old_suite[name].schema), name
        assert tool.describe == old_suite[name].describe, name
        assert tool.deterministic == old_suite[name].deterministic, name
        assert msgspec.json.encode(_schema_for(name, new_suite)) == msgspec.json.encode(
            _schema_for(name, old_suite)
        ), name
        assert required_params(name, new_suite) == required_params(name, old_suite), name
    assert msgspec.json.encode(ollama_tools(new_suite)) == msgspec.json.encode(
        ollama_tools(old_suite)
    )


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
_RUN_CASES: list[tuple[str, dict[str, Any]]] = [
    ("minimal", {"name": "code_review", "inputs": _INPUTS}),
    (
        "full",
        {
            "name": "code_review",
            "inputs": _INPUTS,
            "bundle": "b1",
            "baseline": {"a": 1},
            "context": {"c": 2},
            "await_completion": False,
            "timeout_seconds": 12.5,
        },
    ),
    ("empty dict", {}),
    ("missing name", {"inputs": _INPUTS}),
    ("missing inputs", {"name": "code_review"}),
    ("name null", {"name": None, "inputs": _INPUTS}),
    ("name int", {"name": 7, "inputs": _INPUTS}),
    ("name list", {"name": ["a"], "inputs": _INPUTS}),
    ("inputs string", {"name": "x", "inputs": "repo=."}),
    ("inputs list", {"name": "x", "inputs": [1, 2]}),
    ("inputs null", {"name": "x", "inputs": None}),
    ("inputs number", {"name": "x", "inputs": 5}),
    ("inputs empty object", {"name": "x", "inputs": {}}),
    ("missing both, others given", {"bundle": "b", "timeout_seconds": 3}),
    ("bundle int", {"name": "x", "inputs": _INPUTS, "bundle": 7}),
    ("bundle null", {"name": "x", "inputs": _INPUTS, "bundle": None}),
    ("bundle empty string", {"name": "x", "inputs": _INPUTS, "bundle": ""}),
    ("baseline string", {"name": "x", "inputs": _INPUTS, "baseline": "snap"}),
    ("baseline null", {"name": "x", "inputs": _INPUTS, "baseline": None}),
    ("baseline falsy", {"name": "x", "inputs": _INPUTS, "baseline": {}}),
    ("context list", {"name": "x", "inputs": _INPUTS, "context": [1]}),
    ("context null", {"name": "x", "inputs": _INPUTS, "context": None}),
    ("await string false", {"name": "x", "inputs": _INPUTS, "await_completion": "false"}),
    ("await null", {"name": "x", "inputs": _INPUTS, "await_completion": None}),
    ("await zero", {"name": "x", "inputs": _INPUTS, "await_completion": 0}),
    ("await true", {"name": "x", "inputs": _INPUTS, "await_completion": True}),
    ("timeout stringified", {"name": "x", "inputs": _INPUTS, "timeout_seconds": "5"}),
    ("timeout text", {"name": "x", "inputs": _INPUTS, "timeout_seconds": "soon"}),
    ("timeout null", {"name": "x", "inputs": _INPUTS, "timeout_seconds": None}),
    ("timeout list", {"name": "x", "inputs": _INPUTS, "timeout_seconds": [1]}),
    ("timeout bool", {"name": "x", "inputs": _INPUTS, "timeout_seconds": True}),
    ("timeout int", {"name": "x", "inputs": _INPUTS, "timeout_seconds": 9}),
    ("unknown key", {"name": "x", "inputs": _INPUTS, "surprise": 1}),
    ("unknown key only", {"surprise": 1}),
]


@pytest.mark.parametrize("response", [_RUNNING, _FINALISED], ids=["running", "finalised"])
@pytest.mark.parametrize(("label", "named"), _RUN_CASES, ids=[c[0] for c in _RUN_CASES])
def test_run_topology_byte_identical(
    label: str, named: dict[str, Any], response: dict[str, Any]
) -> None:
    old_client, new_client = _Client(response, _STATUS), _Client(response, _STATUS)
    outcome_ = _compare(
        "run_topology",
        old.make_run_topology(old_client),
        new.make_run_topology(new_client),
        named,
        old_client.calls,
        new_client.calls,
    )
    if label in ("missing name", "empty dict"):
        assert outcome_[1] == "run_topology: missing required argument 'name'"
    if label == "inputs string":
        assert outcome_[1] == "run_topology: `inputs` must be an object; got str"


def test_run_topology_reads_a_real_terminal_record(tmp_path: Path) -> None:
    """A finalised run's `output` is read from the record's tail, identically old and new."""
    record = bundled.record_path("code_review")
    assert record.exists(), f"CI record for code_review not on disk at {record}"
    response = {"run_id": "s_3", "record_root": str(record), "status": "finalised"}
    old_client, new_client = _Client(response, _STATUS), _Client(response, _STATUS)
    result = _compare(
        "run_topology",
        old.make_run_topology(old_client),
        new.make_run_topology(new_client),
        {"name": "code_review", "inputs": _INPUTS},
        old_client.calls,
        new_client.calls,
    )
    assert result[0] == "ok" and '"output":' in result[1]


# ------------------------------------------------------------------ run_topology_poll

_POLL_CASES: list[tuple[str, dict[str, Any]]] = [
    ("full", {"name": "code_review", "run_id": "s_1"}),
    ("empty dict", {}),
    ("missing name", {"run_id": "s_1"}),
    ("missing run_id", {"name": "code_review"}),
    ("name null", {"name": None, "run_id": "s_1"}),
    ("run_id int", {"name": "x", "run_id": 7}),
    ("run_id null", {"name": "x", "run_id": None}),
    ("run_id list", {"name": "x", "run_id": ["a"]}),
    ("name dict", {"name": {"a": 1}, "run_id": "s_1"}),
    ("unknown key", {"name": "x", "run_id": "s_1", "surprise": 1}),
]


@pytest.mark.parametrize(("label", "named"), _POLL_CASES, ids=[c[0] for c in _POLL_CASES])
def test_run_topology_poll_byte_identical(label: str, named: dict[str, Any]) -> None:
    old_client, new_client = _Client(_RUNNING, _STATUS), _Client(_RUNNING, _STATUS)
    result = _compare(
        "run_topology_poll",
        old.make_run_topology_poll(old_client),
        new.make_run_topology_poll(new_client),
        named,
        old_client.calls,
        new_client.calls,
    )
    if label == "missing run_id":
        assert result[1] == "run_topology_poll: missing required argument 'run_id'"


# ------------------------------------------------------------------ inspect_record


@pytest.fixture(scope="module")
def record() -> Path:
    root = bundled.record_path("code_review")
    assert root.exists(), f"CI record for code_review not on disk at {root}"
    return root


def _inspect_pair(tokens: int | None = None) -> tuple[Tool, Tool]:
    return (
        old.make_inspect_record(hmac_key=_KEY, driver_context_tokens=tokens),
        new.make_inspect_record(hmac_key=_KEY, driver_context_tokens=tokens),
    )


def _inspect_cases(record: Path) -> list[tuple[str, dict[str, Any]]]:
    rec = str(record)
    return [
        ("summary default", {"record": rec}),
        ("summary", {"record": rec, "format": "summary"}),
        ("run_graph", {"record": rec, "format": "run_graph"}),
        ("narrate", {"record": rec, "format": "narrate"}),
        ("events", {"record": rec, "format": "events"}),
        ("events kinds", {"record": rec, "format": "events", "filter": {"kinds": ["Verdict"]}}),
        ("events seq_range", {"record": rec, "format": "events", "filter": {"seq_range": [0, 3]}}),
        ("events producer", {"record": rec, "format": "events", "filter": {"producer": "x"}}),
        (
            "events application",
            {"record": rec, "format": "events", "filter": {"application": "zz"}},
        ),
        (
            "events time_range",
            {"record": rec, "format": "events", "filter": {"time_range": [0, 1e12]}},
        ),
        ("events limit", {"record": rec, "format": "events", "limit": 2}),
        ("limit stringified", {"record": rec, "format": "events", "limit": "2"}),
        ("limit zero", {"record": rec, "format": "events", "limit": 0}),
        ("limit text", {"record": rec, "format": "events", "limit": "many"}),
        ("limit null", {"record": rec, "format": "events", "limit": None}),
        ("limit bool", {"record": rec, "format": "events", "limit": True}),
        ("limit negative", {"record": rec, "format": "events", "limit": -3}),
        ("first_divergence no compare", {"record": rec, "format": "first_divergence"}),
        (
            "first_divergence same",
            {"record": rec, "format": "first_divergence", "compare_record": rec},
        ),
        (
            "first_divergence null compare",
            {"record": rec, "format": "first_divergence", "compare_record": None},
        ),
        (
            "first_divergence empty compare",
            {"record": rec, "format": "first_divergence", "compare_record": ""},
        ),
        (
            "first_divergence int compare",
            {"record": rec, "format": "first_divergence", "compare_record": 5},
        ),
        ("format bogus", {"record": rec, "format": "bogus"}),
        ("format null", {"record": rec, "format": None}),
        ("format int", {"record": rec, "format": 3}),
        ("filter string", {"record": rec, "filter": "kinds"}),
        ("filter list", {"record": rec, "filter": [1]}),
        ("filter empty list", {"record": rec, "filter": []}),
        ("filter null", {"record": rec, "format": "events", "filter": None}),
        ("filter number", {"record": rec, "filter": 5}),
        ("empty dict", {}),
        ("missing record, format given", {"format": "events"}),
        ("record null", {"record": None}),
        ("record int", {"record": 5}),
        ("record list", {"record": ["a"]}),
        ("record absent path", {"record": "/nonexistent-436/nothing"}),
        ("record is a file", {"record": __file__}),
        ("continue_from tampered", {"record": rec, "continue_from": "not-a-cursor"}),
        ("continue_from tampered, no record", {"continue_from": "AAAA"}),
        ("continue_from int", {"record": rec, "continue_from": 5}),
        ("continue_from null", {"record": rec, "continue_from": None}),
        ("continue_from empty", {"record": rec, "continue_from": ""}),
        ("unknown key", {"record": rec, "surprise": 1}),
    ]


def test_inspect_record_byte_identical(record: Path) -> None:
    old_tool, new_tool = _inspect_pair()
    cases = _inspect_cases(record)
    assert len(cases) >= 40
    seen: dict[str, tuple[str, str]] = {}
    for label, named in cases:
        seen[label] = _compare("inspect_record", old_tool, new_tool, named)
    # the {"ok": False}-vs-raise result shape is the pre-seam one, byte for byte
    kind, text = seen["continue_from tampered"]
    assert kind == "ok" and json.loads(text) == {
        "ok": False,
        "error": "inspect_record: invalid cursor",
    }
    assert seen["empty dict"] == (
        "ValueError",
        "inspect_record: missing required argument 'record'",
    )
    assert seen["filter string"] == ("ValueError", "inspect_record: `filter` must be an object")
    assert seen["format bogus"][0] == "ValueError"
    assert seen["record absent path"][0] == "ValueError"


def test_inspect_record_pagination_chain_byte_identical(record: Path) -> None:
    """A low token budget forces pagination: every page, with the cursor each side signed,
    is identical, and a cursor from one side is accepted by the other."""
    old_tool, new_tool = _inspect_pair(tokens=200)
    named: dict[str, Any] = {"record": str(record), "format": "events"}
    pages = 0
    while pages < 50:
        out = _compare("inspect_record", old_tool, new_tool, named)
        assert out[0] == "ok"
        page = json.loads(out[1])
        pages += 1
        if not page.get("has_more"):
            break
        named = {"record": str(record), "format": "events", "continue_from": page["cursor"]}
        # the same cursor is read by the pre-seam body and the migrated one alike
        _compare("inspect_record", old_tool, new_tool, {"continue_from": page["cursor"]})
    assert pages >= 2, "record too small to exercise cursor pagination at this cap"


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


_LIST_RECORDS_CASES: list[tuple[str, dict[str, Any]]] = [
    ("empty dict", {}),
    ("status", {"status": "parked"}),
    ("status int", {"status": 5}),
    ("status null", {"status": None}),
    ("status list", {"status": ["parked"]}),
    ("since_ts", {"since_ts": 1015}),
    ("since_ts stringified", {"since_ts": "1015"}),
    ("since_ts text", {"since_ts": "later"}),
    ("since_ts null", {"since_ts": None}),
    ("since_ts list", {"since_ts": [1]}),
    ("since_ts bool", {"since_ts": True}),
    ("topology", {"topology": "code_review"}),
    ("topology null", {"topology": None}),
    ("topology int", {"topology": 3}),
    ("session_name", {"session_name": "alpha"}),
    ("session_name null", {"session_name": None}),
    ("limit", {"limit": 2}),
    ("limit stringified", {"limit": "2"}),
    ("limit zero", {"limit": 0}),
    ("limit negative", {"limit": -1}),
    ("limit text", {"limit": "lots"}),
    ("limit null", {"limit": None}),
    ("limit bool", {"limit": True}),
    ("limit float", {"limit": 2.5}),
    ("all filters", {"status": "parked", "since_ts": 0, "topology": "code_review", "limit": 5}),
    ("unknown key", {"status": "parked", "surprise": 1}),
    ("unknown key only", {"surprise": 1}),
]


@pytest.mark.parametrize(
    ("label", "named"), _LIST_RECORDS_CASES, ids=[c[0] for c in _LIST_RECORDS_CASES]
)
def test_list_records_byte_identical(
    label: str, named: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(time, "time", lambda: 1_700_000_000.0)  # `generated_at`
    root = _sessions(tmp_path)
    _compare("list_records", old.make_list_records(root), new.make_list_records(root), named)


def test_list_records_missing_root_and_bare_list(tmp_path: Path) -> None:
    gone = tmp_path / "gone"
    _compare("list_records", old.make_list_records(gone), new.make_list_records(gone), {"limit": 3})
    # a direct call with the bare empty list the loop never sends: the body reads the defaults
    # (compared by session ids: `generated_at` is the wall clock)
    root = _sessions(tmp_path)
    out_new = run_decoded(new.make_list_records(root), [])
    out_old = old.make_list_records(root).run([])
    assert [r["session_id"] for r in out_new["records"]] == [
        r["session_id"] for r in out_old["records"]
    ]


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


@pytest.mark.parametrize(("label", "named"), _NO_ARG_NAMED, ids=[c[0] for c in _NO_ARG_NAMED])
def test_no_argument_list_tools_byte_identical(label: str, named: dict[str, Any]) -> None:
    _compare("list_topologies", old.make_list_topologies(), new.make_list_topologies(), named)
    _compare(
        "list_applications",
        old.make_list_applications(_specs()),
        new.make_list_applications(_specs()),
        named,
    )
    _compare(
        "list_sessions",
        old.make_list_sessions(_registry()),
        new.make_list_sessions(_registry()),
        named,
    )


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
    tool call (a final answer), identically in the old and new suites, so the bodies' former
    `expects one dict argument` guard has no loop-reachable input."""
    message = {"tool_calls": [{"function": {"name": name, "arguments": raw}}], "content": "hi"}
    old_result = parse_tool_call(message, _by_name(_old_suite()))
    new_result = parse_tool_call(message, _by_name(_new_suite()))
    assert old_result == new_result == ("answer", "hi")
