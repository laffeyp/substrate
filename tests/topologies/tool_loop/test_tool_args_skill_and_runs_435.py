# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 435 — the skill tool (typed `SkillArgs`) and the run/build/review passthrough tools
(loose all-`Any` Structs) read their args as Structs.

For each tool the tables pin what the pre-seam list body produced: the recorded `ToolCall.args` from
`parse_tool_call`, and the body outcome (the decoded `ToolResult` payload, or the exception type and
text) plus every call the body made to what it fronts. The passthrough tools run wrong-shape inputs (a stringified number
where the body coerces, a bare string, a malformed field), the class sprint 434's strict typing broke.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import msgspec
import pytest
from msgspec import Struct

from substrate.session.runs import build as new_build
from substrate.session.runs import review as new_review
from substrate.session.runs.build import _BUILD_SCHEMA, BuildArgs, Card
from substrate.session.runs.hold import _RUN_TOOL_SCHEMA, RunArgs, make_run_tool
from substrate.session.runs.review import _REVIEW_SCHEMA, ReviewArgs
from substrate.session import skills as new_skills
from substrate.session.skills import SkillArgs
from substrate.tools.tools import (
    Tool,
    _schema_for,
    args_schema,
    decode_args,
    ollama_tools,
    parse_tool_call,
    required_params,
)
from tests.support.tool_bytes import mask_root, outcome, run_decoded


def _calls(name: str, named: dict[str, Any], suite: dict[str, Tool]) -> list[Any]:
    kind, (called, args) = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == name
    return list(args)


def _new_outcome(tool: Tool, args: list[Any]) -> tuple[str, Any]:
    kind, text = outcome(lambda a: run_decoded(tool, a), list(args))
    return (kind, json.loads(text)) if kind == "ok" else (kind, text)


@pytest.fixture(autouse=True)
def _no_shipped_skills(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(new_skills, "_shipped_skills_dir", lambda: tmp_path / "no-shipped-skills")


# ---------------------------------------------------------------- the shapes of the Structs


@pytest.mark.parametrize(
    ("struct", "props"),
    [
        (RunArgs, ["run_id", "action", "from_seq", "limit"]),
        (BuildArgs, ["task", "files", "read_first", "notes", "card", "card_file"]),
        (ReviewArgs, ["target", "styles", "focus"]),
    ],
)
def test_passthrough_structs_are_every_schema_property_and_all_any(
    struct: type[Struct], props: list[str]
) -> None:
    assert list(struct.__struct_fields__) == props
    for field in msgspec.structs.fields(struct):
        assert field.type is Any, (struct.__name__, field.name)  # sprint 434: the body validates
    assert len(struct.__struct_defaults__) == len(props)  # every field defaulted: `[]` decodes


def test_the_passthrough_schemas_are_the_tools_own_and_unchanged(tmp_path: Path) -> None:
    suite = {
        "run": make_run_tool("s", _FakeTable()),
        "build": new_build.make_build_tool(lambda c, _x: ("r", "b"), tmp_path),
        "review": new_review.make_review_tool(lambda t, s, f, _x: []),
    }
    own = {"run": _RUN_TOOL_SCHEMA, "build": _BUILD_SCHEMA, "review": _REVIEW_SCHEMA}
    for name, tool in suite.items():
        assert tool.args_type is not None
        assert tool.schema is own[name]
        assert tool.schema is not None and tool.schema["x-args-passthrough"] is True
        assert _schema_for(name, suite) == own[name]
        assert list(tool.schema["properties"]) == list(tool.args_type.__struct_fields__)
    shown = {t["function"]["name"]: t["function"]["parameters"] for t in ollama_tools(suite)}
    assert msgspec.json.encode(shown) == msgspec.json.encode(own)


# ---------------------------------------------------------------- skill


def _skill_repo(tmp_path: Path) -> Path:
    d = tmp_path / ".substrate" / "skills" / "polish"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: polish\ndescription: tidy prose\n---\nbody\n")
    return tmp_path


def test_skill_schema_is_the_args_schema(tmp_path: Path) -> None:
    tool = new_skills.make_skill_tool(_skill_repo(tmp_path))
    assert tool.args_type is SkillArgs
    assert tool.schema == {
        "type": "object",
        "properties": {"name": {"type": "string"}},
        "required": ["name"],
    }
    assert args_schema(SkillArgs) == tool.schema
    suite = {"skill": tool}
    assert _schema_for("skill", suite) == tool.schema
    shown = next(t["function"]["parameters"] for t in ollama_tools(suite))
    assert msgspec.json.encode(shown) == msgspec.json.encode(tool.schema)
    assert tool.describe == (
        "skill(name) -> the full guide for a named task; load one only when the user asks for "
        "it. Available: polish: tidy prose"
    )


_SKILL_CASES = [
    (
        {"name": "polish"},
        ["polish"],
        ("ok", "---\nname: polish\ndescription: tidy prose\n---\nbody\n"),
    ),
    (
        {"name": "nope"},
        ["nope"],
        ("ValueError", "no skill named 'nope'; available: polish: tidy prose"),
    ),
    (
        {"name": "../escape"},
        ["../escape"],
        ("ValueError", "skill name '../escape' is not a plain name (letters, digits, . _ -)"),
    ),
    (
        {"name": ""},
        [""],
        ("ValueError", "skill name '' is not a plain name (letters, digits, . _ -)"),
    ),
    ({"name": 5}, [5], ("ValueError", "no skill named 5; available: polish: tidy prose")),
    ({"name": None}, [None], ("ValueError", "no skill named None; available: polish: tidy prose")),
    (
        {"name": ["polish"]},
        [["polish"]],
        ("ValueError", "skill name \"['polish']\" is not a plain name (letters, digits, . _ -)"),
    ),
]


@pytest.mark.parametrize(
    ("named", "args", "result"), _SKILL_CASES, ids=[str(c[0]) for c in _SKILL_CASES]
)
def test_skill_pinned(tmp_path: Path, named: dict[str, Any], args: list[Any], result: Any) -> None:
    suite = {"skill": new_skills.make_skill_tool(_skill_repo(tmp_path))}
    assert _calls("skill", named, suite) == args
    assert _new_outcome(suite["skill"], args) == result


def test_skill_bare_list_and_missing_name(tmp_path: Path) -> None:
    tool = new_skills.make_skill_tool(_skill_repo(tmp_path))
    assert _new_outcome(tool, ["polish"]) == (
        "ok",
        "---\nname: polish\ndescription: tidy prose\n---\nbody\n",
    )
    suite = {"skill": tool}
    assert required_params("skill", suite) == ["name"]
    assert _calls("skill", {}, suite) == []


# ---------------------------------------------------------------- run


class _FakeTable:
    """What `run` fronts: records each call and answers fixed rows (or refuses, like the real
    table when a run is unknown)."""

    def __init__(self) -> None:
        self.calls: list[tuple[Any, ...]] = []

    def events(self, owner: str, run_id: str, from_seq: int, limit: int) -> list[dict[str, Any]]:
        self.calls.append(("events", owner, run_id, from_seq, limit))
        if run_id == "missing":
            raise KeyError(run_id)
        return [{"seq": from_seq + i, "kind": "k", "payload": None} for i in range(2)]

    def replay(self, owner: str, run_id: str) -> dict[str, Any]:
        self.calls.append(("replay", owner, run_id))
        if run_id == "missing":
            raise KeyError(run_id)
        return {"frame_count": 3, "complete": True, "decisions_verified": 1, "mismatches": []}

    def stop(self, owner: str, run_id: str) -> None:
        self.calls.append(("stop", owner, run_id))
        if run_id == "missing":
            raise KeyError(run_id)

    def listing(self, owner: str) -> list[dict[str, Any]]:
        self.calls.append(("listing", owner))
        return [{"run_id": "r_a"}, {"run_id": "r_b"}]


# The raw lists a caller (not the loop) can hand a body: a bare string, nothing, a non-dict first item.
# The raw lists a caller (not the loop) can hand a body: a bare string, nothing, a non-dict first item.
_RUN_CASES = [
    (
        {"run_id": "r1", "action": "stop"},
        ("ok", {"run_id": "r1", "action": "stop", "ok": True}),
        [("stop", "s_owner", "r1")],
    ),
    (
        {"run_id": "r1", "action": "replay"},
        ("ok", {"frame_count": 3, "complete": True, "decisions_verified": 1, "mismatches": []}),
        [("replay", "s_owner", "r1")],
    ),
    (
        {"run_id": "r1", "action": "events"},
        (
            "ok",
            {
                "events": [
                    {"seq": 0, "kind": "k", "payload": None},
                    {"seq": 1, "kind": "k", "payload": None},
                ]
            },
        ),
        [("events", "s_owner", "r1", 0, 50)],
    ),
    (
        {"run_id": "r1", "action": "events", "from_seq": 3, "limit": 2},
        (
            "ok",
            {
                "events": [
                    {"seq": 3, "kind": "k", "payload": None},
                    {"seq": 4, "kind": "k", "payload": None},
                ],
                "next": "more follow: run(run_id='r1', action='events', from_seq=5)",
            },
        ),
        [("events", "s_owner", "r1", 3, 2)],
    ),
    (
        {"run_id": "r1", "action": "events", "from_seq": "3", "limit": "5"},
        (
            "ok",
            {
                "events": [
                    {"seq": 3, "kind": "k", "payload": None},
                    {"seq": 4, "kind": "k", "payload": None},
                ]
            },
        ),
        [("events", "s_owner", "r1", 3, 5)],
    ),
    (
        {"run_id": "r1", "action": "events", "limit": "many"},
        ("ValueError", "invalid literal for int() with base 10: 'many'"),
        [],
    ),
    (
        {"run_id": "r1", "action": "events", "from_seq": [1]},
        (
            "TypeError",
            "int() argument must be a string, a bytes-like object or a real number, not 'list'",
        ),
        [],
    ),
    (
        {"run_id": "r1", "action": "events", "from_seq": None},
        (
            "TypeError",
            "int() argument must be a string, a bytes-like object or a real number, not 'NoneType'",
        ),
        [],
    ),
    (
        {"run_id": "r1", "action": "events", "limit": None},
        (
            "TypeError",
            "int() argument must be a string, a bytes-like object or a real number, not 'NoneType'",
        ),
        [],
    ),
    (
        {"run_id": "r1", "action": "events", "limit": 2.9},
        (
            "ok",
            {
                "events": [
                    {"seq": 0, "kind": "k", "payload": None},
                    {"seq": 1, "kind": "k", "payload": None},
                ],
                "next": "more follow: run(run_id='r1', action='events', from_seq=2)",
            },
        ),
        [("events", "s_owner", "r1", 0, 2)],
    ),
    (
        {"run_id": "r1", "action": "events", "limit": True},
        (
            "ok",
            {
                "events": [
                    {"seq": 0, "kind": "k", "payload": None},
                    {"seq": 1, "kind": "k", "payload": None},
                ]
            },
        ),
        [("events", "s_owner", "r1", 0, 1)],
    ),
    (
        {"run_id": "r1", "action": "pause"},
        ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got 'pause'"),
        [],
    ),
    (
        {"run_id": "r1", "action": 5},
        ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got '5'"),
        [],
    ),
    (
        {"run_id": "r1", "action": None},
        ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got 'None'"),
        [],
    ),
    (
        {"run_id": "r1", "action": ["stop"]},
        ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got \"['stop']\""),
        [],
    ),
    (
        {"run_id": "r1"},
        ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"),
        [],
    ),
    (
        {"action": "stop"},
        ("ok", {"run_id": "", "action": "stop", "ok": True}),
        [("stop", "s_owner", "")],
    ),
    (
        {"run_id": None, "action": "stop"},
        ("ok", {"run_id": "None", "action": "stop", "ok": True}),
        [("stop", "s_owner", "None")],
    ),
    (
        {"run_id": 7, "action": "stop"},
        ("ok", {"run_id": "7", "action": "stop", "ok": True}),
        [("stop", "s_owner", "7")],
    ),
    (
        {"run_id": "missing", "action": "stop"},
        ("ValueError", "run: no run 'missing'; this session's runs: r_a, r_b"),
        [("stop", "s_owner", "missing"), ("listing", "s_owner")],
    ),
    (
        {"run_id": "missing", "action": "events"},
        ("ValueError", "run: no run 'missing'; this session's runs: r_a, r_b"),
        [("events", "s_owner", "missing", 0, 50), ("listing", "s_owner")],
    ),
    (
        {"run_id": "missing", "action": "replay"},
        ("ValueError", "run: no run 'missing'; this session's runs: r_a, r_b"),
        [("replay", "s_owner", "missing"), ("listing", "s_owner")],
    ),
    (
        {"run_id": "r1", "action": "stop", "unknown": 1},
        ("ok", {"run_id": "r1", "action": "stop", "ok": True}),
        [("stop", "s_owner", "r1")],
    ),
    ({}, ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"), []),
]

_RUN_RAW_CASES = [
    (
        ["stop"],
        ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"),
        [],
    ),
    ([], ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"), []),
    ([5], ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"), []),
    (
        [["x"]],
        ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"),
        [],
    ),
    ([None], ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"), []),
    ([{}], ("ValueError", "run: action must be one of ['stop', 'events', 'replay']; got ''"), []),
]


@pytest.mark.parametrize(
    ("named", "result", "calls"), _RUN_CASES, ids=[str(c[0]) for c in _RUN_CASES]
)
def test_run_pinned(named: dict[str, Any], result: Any, calls: list[tuple[Any, ...]]) -> None:
    table = _FakeTable()
    tool = make_run_tool("s_owner", table)
    assert _calls("run", named, {"run": tool}) == [named]
    assert _new_outcome(tool, [named]) == result
    assert table.calls == calls


@pytest.mark.parametrize(
    ("raw", "result", "calls"), _RUN_RAW_CASES, ids=[repr(c[0]) for c in _RUN_RAW_CASES]
)
def test_run_raw_lists_pinned(raw: list[Any], result: Any, calls: list[tuple[Any, ...]]) -> None:
    table = _FakeTable()
    assert _new_outcome(make_run_tool("s_owner", table), raw) == result
    assert table.calls == calls


# ---------------------------------------------------------------- build


def _build_tool(root: Path) -> tuple[Tool, list[Card]]:
    cards: list[Card] = []
    tool = new_build.make_build_tool(lambda c, _x: cards.append(c) or ("r", "build/r"), root)
    return tool, cards


def _prep_build_root(tmp_path: Path) -> Path:
    root = tmp_path / "sub"
    root.mkdir()
    (root / "card.md").write_text("## scope\nadd d.txt\n")
    (tmp_path / "outside.md").write_text("no")
    return root


_BUILT = (
    "ok",
    {
        "run_id": "r",
        "branch": "build/r",
        "next": "the builder's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r', action='events') shows its progress; run(run_id='r', action='stop') stops it.",
    },
)

_CARD = {"task": "", "files": [], "read_first": [], "notes": "", "text": ""}

# A bare string is the task. (A bare falsy NON-string first item, `[0]` or `[[]]`, is the one raw-list
# input that differs: `card_from_form` reads `form.get("task") or ""`, and the Struct cannot tell a
# bare `0` from `{"task": 0}`. The loop never produces it: a passthrough call is always `[dict]`.)
_BUILD_CASES = [
    ({"task": "add b.txt"}, _BUILT, [{**_CARD, "task": "add b.txt"}]),
    ({"task": "  padded  "}, _BUILT, [{**_CARD, "task": "padded"}]),
    (
        {"task": "t", "files": ["a.py", "b.py"], "read_first": ["c.py"], "notes": " n "},
        _BUILT,
        [{**_CARD, "task": "t", "files": ["a.py", "b.py"], "read_first": ["c.py"], "notes": " n "}],
    ),
    (
        {"task": "t", "files": "a.py"},
        _BUILT,
        [{**_CARD, "task": "t", "files": ["a", ".", "p", "y"]}],
    ),
    ({"task": "t", "files": 5}, ("TypeError", "'int' object is not iterable"), []),
    ({"task": "t", "files": [1, None]}, _BUILT, [{**_CARD, "task": "t", "files": ["1", "None"]}]),
    ({"task": "t", "read_first": {"k": 1}}, _BUILT, [{**_CARD, "task": "t", "read_first": ["k"]}]),
    ({"task": "t", "files": None, "read_first": None}, _BUILT, [{**_CARD, "task": "t"}]),
    ({"task": "t", "notes": 7}, _BUILT, [{**_CARD, "task": "t", "notes": "7"}]),
    ({"task": "t", "notes": None}, _BUILT, [{**_CARD, "task": "t"}]),
    (
        {"task": "t", "card": "## scope\ncard text"},
        _BUILT,
        [{**_CARD, "task": "t", "text": "## scope\ncard text"}],
    ),
    ({"task": "t", "card": 12}, _BUILT, [{**_CARD, "task": "t", "text": "12"}]),
    (
        {"task": "t", "card_file": "card.md"},
        _BUILT,
        [{**_CARD, "task": "t", "text": "## scope\nadd d.txt\n"}],
    ),
    (
        {"task": "t", "card_file": "../outside.md"},
        ("ValueError", "build: the card file '../outside.md' is outside the workspace"),
        [],
    ),
    (
        {"task": "t", "card_file": "absent.md"},
        ("FileNotFoundError", "[Errno 2] No such file or directory: '<root>/absent.md'"),
        [],
    ),
    (
        {"task": "t", "card_file": "  card.md  "},
        _BUILT,
        [{**_CARD, "task": "t", "text": "## scope\nadd d.txt\n"}],
    ),
    (
        {"task": "t", "card_file": 5},
        ("FileNotFoundError", "[Errno 2] No such file or directory: '<root>/5'"),
        [],
    ),
    (
        {"task": "t", "card": "kept?", "card_file": "card.md"},
        _BUILT,
        [{**_CARD, "task": "t", "text": "## scope\nadd d.txt\n"}],
    ),
    ({"task": 5}, _BUILT, [{**_CARD, "task": "5"}]),
    ({"task": 0}, ("ValueError", "build: say what to build (task)"), []),
    ({"task": ""}, ("ValueError", "build: say what to build (task)"), []),
    ({"task": None}, ("ValueError", "build: say what to build (task)"), []),
    ({"task": ["a", "b"]}, _BUILT, [{**_CARD, "task": "['a', 'b']"}]),
    ({"task": "   "}, ("ValueError", "build: say what to build (task)"), []),
    ({"files": ["x"]}, ("ValueError", "build: say what to build (task)"), []),
    ({"task": "t", "unknown": 1}, _BUILT, [{**_CARD, "task": "t"}]),
    ({}, ("ValueError", "build: say what to build (task)"), []),
]

_BUILD_RAW_CASES = [
    (["add c.txt"], _BUILT, [{**_CARD, "task": "add c.txt"}]),
    ([], ("ValueError", "build: say what to build (task)"), []),
    (["  "], ("ValueError", "build: say what to build (task)"), []),
    ([[1]], _BUILT, [{**_CARD, "task": "[1]"}]),
    (["0"], _BUILT, [{**_CARD, "task": "0"}]),
]


@pytest.mark.parametrize(
    ("named", "result", "cards"), _BUILD_CASES, ids=[str(c[0]) for c in _BUILD_CASES]
)
def test_build_pinned(
    tmp_path: Path, named: dict[str, Any], result: Any, cards: list[dict[str, Any]]
) -> None:
    root = _prep_build_root(tmp_path)
    tool, started = _build_tool(root)
    assert _calls("build", named, {"build": tool}) == [named]
    assert mask_root(_new_outcome(tool, [named]), root) == result
    assert [msgspec.to_builtins(c) for c in started] == cards


@pytest.mark.parametrize(
    ("raw", "result", "cards"), _BUILD_RAW_CASES, ids=[repr(c[0]) for c in _BUILD_RAW_CASES]
)
def test_build_raw_lists_pinned(
    tmp_path: Path, raw: list[Any], result: Any, cards: list[dict[str, Any]]
) -> None:
    root = _prep_build_root(tmp_path)
    tool, started = _build_tool(root)
    assert mask_root(_new_outcome(tool, raw), root) == result
    assert [msgspec.to_builtins(c) for c in started] == cards


# ---------------------------------------------------------------- review


def _review_tool() -> tuple[Tool, list[tuple[str, list[str], str]]]:
    seen: list[tuple[str, list[str], str]] = []

    def start(t: str, s: list[str], f: str, _x: object = None) -> list[str]:
        seen.append((t, s, f))
        return [f"r-{x}" for x in s]

    return new_review.make_review_tool(start), seen


# (A bare `[None]` differs, as for build: `decode_args` skips a `None` element so the field default
# applies, where the old body read `str(None)`. The loop never produces it.)
_REVIEW_CASES = [
    (
        {"target": "feature"},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("feature", ["defects"], "")],
    ),
    (
        {"target": "main..x", "styles": ["design"], "focus": "names"},
        (
            "ok",
            {
                "runs": ["r-design"],
                "styles": ["design"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-design', action='events') shows its progress; run(run_id='r-design', action='stop') stops it.",
            },
        ),
        [("main..x", ["design"], "names")],
    ),
    (
        {"target": "t", "styles": ["defects", "security"]},
        (
            "ok",
            {
                "runs": ["r-defects", "r-security"],
                "styles": ["defects", "security"],
                "next": "each reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id=<one of r-defects, r-security>, action='events') shows its progress; action='stop' stops it.",
            },
        ),
        [("t", ["defects", "security"], "")],
    ),
    (
        {"target": "t", "styles": "design"},
        (
            "ok",
            {
                "runs": ["r-d", "r-e", "r-s", "r-i", "r-g", "r-n"],
                "styles": ["d", "e", "s", "i", "g", "n"],
                "next": "each reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id=<one of r-d, r-e, r-s, r-i, r-g, r-n>, action='events') shows its progress; action='stop' stops it.",
            },
        ),
        [("t", ["d", "e", "s", "i", "g", "n"], "")],
    ),
    (
        {"target": "t", "styles": [1, 2]},
        (
            "ok",
            {
                "runs": ["r-1", "r-2"],
                "styles": ["1", "2"],
                "next": "each reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id=<one of r-1, r-2>, action='events') shows its progress; action='stop' stops it.",
            },
        ),
        [("t", ["1", "2"], "")],
    ),
    (
        {"target": "t", "styles": []},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("t", ["defects"], "")],
    ),
    (
        {"target": "t", "styles": None},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("t", ["defects"], "")],
    ),
    ({"target": "t", "styles": 5}, ("TypeError", "'int' object is not iterable"), []),
    (
        {"target": "t", "styles": {"a": 1}},
        (
            "ok",
            {
                "runs": ["r-a"],
                "styles": ["a"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-a', action='events') shows its progress; run(run_id='r-a', action='stop') stops it.",
            },
        ),
        [("t", ["a"], "")],
    ),
    (
        {"target": "t", "focus": 7},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("t", ["defects"], "7")],
    ),
    (
        {"target": "t", "focus": None},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("t", ["defects"], "None")],
    ),
    (
        {"target": 5},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("5", ["defects"], "")],
    ),
    (
        {"target": None},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("None", ["defects"], "")],
    ),
    (
        {"target": ["a.py", "b.py"]},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("['a.py', 'b.py']", ["defects"], "")],
    ),
    (
        {"target": "   "},
        ("ValueError", "review: say what to review (target): a branch, a range or files"),
        [],
    ),
    (
        {"target": ""},
        ("ValueError", "review: say what to review (target): a branch, a range or files"),
        [],
    ),
    (
        {"styles": ["design"]},
        ("ValueError", "review: say what to review (target): a branch, a range or files"),
        [],
    ),
    (
        {"target": "t", "unknown": 1},
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("t", ["defects"], "")],
    ),
    ({}, ("ValueError", "review: say what to review (target): a branch, a range or files"), []),
]

_REVIEW_RAW_CASES = [
    (
        ["feature"],
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("feature", ["defects"], "")],
    ),
    ([], ("ValueError", "review: say what to review (target): a branch, a range or files"), []),
    (["  "], ("ValueError", "review: say what to review (target): a branch, a range or files"), []),
    (
        [5],
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("5", ["defects"], "")],
    ),
    (
        [["a"]],
        (
            "ok",
            {
                "runs": ["r-defects"],
                "styles": ["defects"],
                "next": "the reviewer's report comes to you once, when it finishes; carry on meanwhile. run(run_id='r-defects', action='events') shows its progress; run(run_id='r-defects', action='stop') stops it.",
            },
        ),
        [("['a']", ["defects"], "")],
    ),
]


@pytest.mark.parametrize(
    ("named", "result", "seen"), _REVIEW_CASES, ids=[str(c[0]) for c in _REVIEW_CASES]
)
def test_review_pinned(
    named: dict[str, Any], result: Any, seen: list[tuple[str, list[str], str]]
) -> None:
    tool, started = _review_tool()
    assert _calls("review", named, {"review": tool}) == [named]
    assert _new_outcome(tool, [named]) == result
    assert started == seen


@pytest.mark.parametrize(
    ("raw", "result", "seen"), _REVIEW_RAW_CASES, ids=[repr(c[0]) for c in _REVIEW_RAW_CASES]
)
def test_review_raw_lists_pinned(
    raw: list[Any], result: Any, seen: list[tuple[str, list[str], str]]
) -> None:
    tool, started = _review_tool()
    assert _new_outcome(tool, raw) == result
    assert started == seen


# ---------------------------------------------------------------- the decode seam is not changed


def test_a_bare_string_zips_into_the_first_field() -> None:
    assert decode_args(
        Tool("r", "", False, lambda a, ctx=None: a, args_type=RunArgs), ["s"]
    ) == RunArgs(run_id="s")
    assert decode_args(
        Tool(
            "b", "", False, lambda a, ctx=None: a, {"x-args-passthrough": True}, args_type=BuildArgs
        ),
        ["s"],
    ) == BuildArgs(task="s")
    assert decode_args(
        Tool(
            "v",
            "",
            False,
            lambda a, ctx=None: a,
            {"x-args-passthrough": True},
            args_type=ReviewArgs,
        ),
        ["s"],
    ) == ReviewArgs(target="s")
