# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 434 — delegate (a passthrough tool) reads a typed `DelegateArgs`.

The recorded `ToolCall.args` stays `[dict]` and the model-facing schema (with its
`x-args-passthrough` marker) stays the Tool's own dict; `decode_args` turns the recorded list into
the Struct the body reads. The table compares each Struct field with what the pre-seam body read
from the same list (`args.get(...)`, the bare-string fallback `{"task": str(a[0])}`).
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate.topologies.session.registry import SessionRegistry
from substrate.topologies.tool_loop import delegate as new_mod
from substrate.topologies.tool_loop.delegate import DelegateArgs, make_delegate
from substrate.topologies.tool_loop.tools import (
    decode_args,
    ollama_tools,
    parse_tool_call,
)
from tests.support import delegate_pre_seam_434 as old_mod
from tests.support.tool_bytes import outcome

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
    decoded = decode_args(suite["delegate"], list(args))
    assert isinstance(decoded, DelegateArgs), label
    old = _old_view(list(args))
    new = _fields(decoded)
    # `model` is "" by default in the Struct; the body only tests its truthiness
    assert bool(new.pop("model")) == bool(old.pop("model")), label
    assert new == old, label
    assert decoded.baseline is msgspec.UNSET, label


@pytest.mark.parametrize("recorded", [["just a task"], [""], []])
def test_a_bare_recorded_call_still_yields_task(tmp_path: Path, recorded: list[Any]) -> None:
    decoded = decode_args(_suite(tmp_path)["delegate"], list(recorded))
    assert isinstance(decoded, DelegateArgs)
    assert decoded.task == _old_view(recorded)["task"]
    assert _fields(decoded)["children"] is None


def test_baseline_survives_the_decode_so_the_body_can_refuse_it(tmp_path: Path) -> None:
    decoded = decode_args(_suite(tmp_path)["delegate"], [{"task": "hi", "baseline": {"a": 1}}])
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


# ── wrong-shape inputs: the recorded args and the outcome are byte-identical, old body vs new ──

_WRONG_SHAPE: list[tuple[str, dict[str, Any]]] = [
    ("timeout numeric string", {"task": "x", "timeout_seconds": "5"}),
    ("timeout non-numeric", {"task": "x", "timeout_seconds": "soon"}),
    ("timeout list", {"task": "x", "timeout_seconds": [1]}),
    ("children not a list", {"task": "x", "children": "c0"}),
    ("children empty", {"task": "x", "children": []}),
    ("children with a non-dict", {"task": "x", "children": [{"task": "a"}, "b"]}),
    ("children duplicate names", {"task": "x", "children": [{"name": "a"}, {"name": "a"}]}),
    ("children ok", {"task": "", "children": [{"task": "one"}, {"task": "two"}]}),
    ("context not a dict", {"task": "x", "context": "all of it"}),
    ("context list", {"task": "x", "context": [1, 2]}),
    ("task int", {"task": 5}),
    ("task null", {"task": None}),
    ("model int", {"task": "x", "model": 7}),
    ("model null", {"task": "x", "model": None}),
    ("standing name int", {"task": "x", "child_session_name": 3}),
    ("baseline present", {"task": "hi", "baseline": {"foo": "bar"}}),
    ("baseline null", {"task": "hi", "baseline": None}),
    ("unknown key ignored", {"task": "x", "colour": "red"}),
]


def _recording(mod: Any, monkeypatch: pytest.MonkeyPatch, calls: list[dict[str, Any]]) -> None:
    def fake_child(registry: Any, parent: Any, **kw: Any) -> dict[str, Any]:
        # sprint 440: the pre-seam body passes `cancel_hooks` (a list or None), the body now passes a
        # `register_cancel` registrar; with no call context both register nothing, so both record
        # the same `registers_cancel=False` and every other kwarg compares as before.
        kw = dict(kw)
        no_hooks = kw.pop("cancel_hooks", None) is None
        no_registrar = kw.pop("register_cancel", None) in (
            None,
            getattr(mod, "_register_nothing", None),
        )
        calls.append({**kw, "registers_cancel": not (no_hooks and no_registrar)})
        return {"ok": True, "answer": "A", "session_id": "s_x", "child_root": "r"}

    monkeypatch.setattr(mod, "_session_child", fake_child)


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


@pytest.mark.parametrize(("label", "named"), _WRONG_SHAPE, ids=[t[0] for t in _WRONG_SHAPE])
def test_wrong_shape_inputs_are_byte_identical_to_the_pre_seam_body(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, label: str, named: dict[str, Any]
) -> None:
    old_calls: list[dict[str, Any]] = []
    new_calls: list[dict[str, Any]] = []
    _recording(old_mod, monkeypatch, old_calls)
    _recording(new_mod, monkeypatch, new_calls)
    ws = tmp_path / "ws"  # one workspace for both, so the child kwargs compare equal
    ws.mkdir()
    old_tool = old_mod.make_delegate(
        session_registry=_registry(tmp_path / "o", ws), parent_session_id="s_parent"
    )
    new_tool = make_delegate(
        session_registry=_registry(tmp_path / "n", ws), parent_session_id="s_parent"
    )
    kind, (called, args) = parse_tool_call(
        {"tool_calls": [{"function": {"name": "delegate", "arguments": named}}]},
        {"delegate": new_tool},
    )
    assert kind == "tool" and called == "delegate", label
    assert args == [named], label
    recorded = msgspec.json.encode(args)
    old = outcome(old_tool.run, list(args))
    new = outcome(lambda a: new_tool.run(decode_args(new_tool, a)), list(args))
    assert new == old, (label, old, new)
    assert msgspec.json.encode(args) == recorded, label
    assert new_calls == old_calls, label  # what reached the child: task, driver, timeout, hooks
