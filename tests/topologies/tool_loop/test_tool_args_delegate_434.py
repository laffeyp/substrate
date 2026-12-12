# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 434 — delegate (a passthrough tool) reads a typed `DelegateArgs`.

The recorded `ToolCall.args` stays `[dict]` and the model-facing schema (with its
`x-args-passthrough` marker) stays the Tool's own dict; `decode_arguments` turns the recorded list
into the Struct the body reads. The table compares each Struct field with what the pre-seam body
read from the same list (`args.get(...)`, the bare-string fallback `{"task": str(a[0])}`).
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate.session.registry import SessionRegistry
from substrate.session import delegate as new_mod
from substrate.session.delegate import DelegateArgs, make_delegate
from substrate.agents.tools.tool_arguments import decode_arguments, ollama_tools, parse_tool_call
from tests.support.tool_bytes import mask_root, observe

_FIELDS = ("task", "model", "child_session_name", "context", "timeout_seconds", "children")


def _suite(root: Path) -> dict[str, Any]:
    registry = SessionRegistry(base=root / "sessions", session_topology_factory=lambda *a: None)
    return {"delegate": make_delegate(session_registry=registry, parent_session_id="s_parent")}


def _old_view(a: list[Any]) -> dict[str, Any]:
    """The values the pre-seam `run` read from the recorded list, by schema property."""
    if a and isinstance(a[0], Mapping):
        args = dict(a[0])
    elif a:
        args = {"task": str(a[0])}
    else:
        args = {"task": ""}
    raw_timeout = args.get("timeout_seconds")
    return {
        "task": str(args.get("task", "")),
        "model": args.get("model"),
        "child_session_name": args.get("child_session_name"),
        "context": args.get("context"),
        "timeout_seconds": float(raw_timeout) if raw_timeout is not None else None,
        "children": args.get("children"),
    }


_TABLE: list[tuple[str, dict[str, Any]]] = [
    ("task only", {"task": "look around"}),
    ("task + model", {"task": "x", "model": "other-model"}),
    ("standing session", {"task": "review", "child_session_name": "reviewer"}),
    ("timeout int", {"task": "x", "timeout_seconds": 45}),
    ("timeout float", {"task": "x", "timeout_seconds": 2.5}),
    (
        "context",
        {"task": "go on", "context": {"parent_seq_range": [0, 20], "kinds": ["ParentReply"]}},
    ),
    (
        "children",
        {"task": "", "children": [{"task": "one"}, {"task": "two", "driver": "third-model"}]},
    ),
    (
        "full",
        {
            "task": "t",
            "model": "m",
            "child_session_name": "n",
            "context": {"kinds": ["a"]},
            "timeout_seconds": 3,
            "children": [{"task": "c", "name": "k"}],
        },
    ),
    ("explicit nulls", {"task": "x", "model": None, "timeout_seconds": None, "context": None}),
    ("empty dict", {}),
]


def _fields(args: DelegateArgs) -> dict[str, Any]:
    return {f: getattr(args, f) for f in _FIELDS}


@pytest.mark.parametrize(("label", "named"), _TABLE, ids=[t[0] for t in _TABLE])
def test_decoded_fields_equal_the_old_reads(tmp_path: Path, label: str, named: dict[str, Any]):
    suite = _suite(tmp_path)
    kind, (called, args) = parse_tool_call(
        {"tool_calls": [{"function": {"name": "delegate", "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == "delegate", label
    assert args == [named], label  # the record: the model's whole named dict, one element
    assert msgspec.json.encode(args) == msgspec.json.encode([named]), label
    decoded = decode_arguments(suite["delegate"], list(args))
    assert isinstance(decoded, DelegateArgs), label
    old = _old_view(list(args))
    new = _fields(decoded)
    # `model` is "" by default in the Struct; the body only tests its truthiness
    assert bool(new.pop("model")) == bool(old.pop("model")), label
    assert new == old, label
    assert decoded.baseline is msgspec.UNSET, label


@pytest.mark.parametrize("recorded", [["just a task"], [""], []])
def test_a_bare_recorded_call_still_yields_task(tmp_path: Path, recorded: list[Any]) -> None:
    decoded = decode_arguments(_suite(tmp_path)["delegate"], list(recorded))
    assert isinstance(decoded, DelegateArgs)
    assert decoded.task == _old_view(recorded)["task"]
    assert _fields(decoded)["children"] is None


def test_baseline_survives_the_decode_so_the_body_can_refuse_it(tmp_path: Path) -> None:
    decoded = decode_arguments(_suite(tmp_path)["delegate"], [{"task": "hi", "baseline": {"a": 1}}])
    assert decoded.baseline == {"a": 1}
    with pytest.raises(ValueError, match="baseline"):
        _suite(tmp_path)["delegate"].run(decoded)


def test_the_tool_carries_its_args_type_and_its_own_passthrough_schema(tmp_path: Path) -> None:
    tool = _suite(tmp_path)["delegate"]
    assert tool.args_type is DelegateArgs
    assert tool.schema is not None and tool.schema["x-args-passthrough"] is True
    assert tool.schema["required"] == ["task"]
    assert list(tool.schema["properties"]) == list(_FIELDS)
    # the model is shown the Tool's own dict, byte for byte, not a schema derived from the Struct
    shown = next(
        t["function"]["parameters"]
        for t in ollama_tools({"delegate": tool})
        if t["function"]["name"] == "delegate"
    )
    assert msgspec.json.encode(shown) == msgspec.json.encode(tool.schema)
    assert shown["x-args-passthrough"] is True


_CHILD_CALL = {
    "task": "x",
    "driver": "parent-model",
    "workspace": "<root>",
    "workspace_shape": "flat",
    "bundle": "standard",
    "tools": None,
    "name": None,
    "timeout_seconds": None,
    "registers_cancel": False,
}

_WRONG_SHAPE: list[tuple[str, dict[str, Any], tuple[str, Any], list[dict[str, Any]]]] = [
    (
        "timeout numeric string",
        {"task": "x", "timeout_seconds": "5"},
        ("ok", {"answer": "A", "session_id": "s_x", "child_root": "r"}),
        [{**_CHILD_CALL, "timeout_seconds": 5.0}],
    ),
    (
        "timeout non-numeric",
        {"task": "x", "timeout_seconds": "soon"},
        ("ValueError", "could not convert string to float: 'soon'"),
        [],
    ),
    (
        "timeout list",
        {"task": "x", "timeout_seconds": [1]},
        ("TypeError", "float() argument must be a string or a real number, not 'list'"),
        [],
    ),
    (
        "children not a list",
        {"task": "x", "children": "c0"},
        ("ValueError", "delegate: children must be a non-empty list of session specs"),
        [],
    ),
    (
        "children empty",
        {"task": "x", "children": []},
        ("ValueError", "delegate: children must be a non-empty list of session specs"),
        [],
    ),
    (
        "children with a non-dict",
        {"task": "x", "children": [{"task": "a"}, "b"]},
        ("ValueError", "delegate: children[1] must be a dict of session spec fields"),
        [],
    ),
    (
        "children duplicate names",
        {"task": "x", "children": [{"name": "a"}, {"name": "a"}]},
        ("ValueError", "delegate: children carry duplicate name 'a'; names must be unique"),
        [],
    ),
    (
        "children ok",
        {"task": "", "children": [{"task": "one"}, {"task": "two"}]},
        (
            "ok",
            {
                "ok": True,
                "answers": {"c0": "A", "c1": "A"},
                "session_ids": {"c0": "s_x", "c1": "s_x"},
                "child_roots": {"c0": "r", "c1": "r"},
                "via": "fanout:2",
            },
        ),
        [{**_CHILD_CALL, "task": "one"}, {**_CHILD_CALL, "task": "two"}],
    ),
    (
        "context not a dict",
        {"task": "x", "context": "all of it"},
        ("ok", {"answer": "A", "session_id": "s_x", "child_root": "r", "via": "context_slice"}),
        [_CHILD_CALL],
    ),
    (
        "context list",
        {"task": "x", "context": [1, 2]},
        ("ok", {"answer": "A", "session_id": "s_x", "child_root": "r", "via": "context_slice"}),
        [_CHILD_CALL],
    ),
    (
        "task int",
        {"task": 5},
        ("ok", {"answer": "A", "session_id": "s_x", "child_root": "r"}),
        [{**_CHILD_CALL, "task": "5"}],
    ),
    (
        "task null",
        {"task": None},
        ("ok", {"answer": "A", "session_id": "s_x", "child_root": "r"}),
        [{**_CHILD_CALL, "task": "None"}],
    ),
    (
        "model int",
        {"task": "x", "model": 7},
        (
            "ok",
            {"answer": "A", "session_id": "s_x", "child_root": "r", "via": "different_driver:7"},
        ),
        [{**_CHILD_CALL, "driver": "7"}],
    ),
    (
        "model null",
        {"task": "x", "model": None},
        ("ok", {"answer": "A", "session_id": "s_x", "child_root": "r"}),
        [_CHILD_CALL],
    ),
    (
        "standing name int",
        {"task": "x", "child_session_name": 3},
        ("ValueError", "delegate: unknown session name: '3'"),
        [],
    ),
    (
        "baseline present",
        {"task": "hi", "baseline": {"foo": "bar"}},
        (
            "ValueError",
            "delegate: `baseline` is not taken; a child session records its own environment",
        ),
        [],
    ),
    (
        "baseline null",
        {"task": "hi", "baseline": None},
        (
            "ValueError",
            "delegate: `baseline` is not taken; a child session records its own environment",
        ),
        [],
    ),
    (
        "unknown key ignored",
        {"task": "x", "colour": "red"},
        ("ok", {"answer": "A", "session_id": "s_x", "child_root": "r"}),
        [_CHILD_CALL],
    ),
]


def _recording(monkeypatch: pytest.MonkeyPatch, calls: list[dict[str, Any]]) -> None:
    def fake_child(registry: Any, parent: Any, **kw: Any) -> dict[str, Any]:
        kw = dict(kw)
        registrar = kw.pop("register_cancel", None)
        registers = registrar not in (None, getattr(new_mod, "_register_nothing", None))
        calls.append({**kw, "registers_cancel": registers})
        return {"ok": True, "answer": "A", "session_id": "s_x", "child_root": "r"}

    monkeypatch.setattr(new_mod, "_session_child", fake_child)


def _registry(base: Path, ws: Path) -> SessionRegistry:
    reg = SessionRegistry(base=base / "sessions", session_topology_factory=lambda *a: None)
    reg.create(
        session_id="s_parent",
        name=None,
        driver="parent-model",
        workspace=str(ws),
        workspace_shape="flat",
        bundle="standard",
        seed="",
    )
    return reg


@pytest.mark.parametrize(
    ("label", "named", "result", "calls"), _WRONG_SHAPE, ids=[t[0] for t in _WRONG_SHAPE]
)
def test_wrong_shape_inputs_pinned(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    label: str,
    named: dict[str, Any],
    result: tuple[str, Any],
    calls: list[dict[str, Any]],
) -> None:
    seen: list[dict[str, Any]] = []
    _recording(monkeypatch, seen)
    ws = tmp_path / "ws"
    ws.mkdir()
    tool = make_delegate(session_registry=_registry(tmp_path, ws), parent_session_id="s_parent")
    assert observe({"delegate": tool}, "delegate", named) == ([named], result)
    assert mask_root(seen, ws) == calls
