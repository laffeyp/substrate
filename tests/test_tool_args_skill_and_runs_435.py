# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 435 — the skill tool (typed `SkillArgs`) and the run/build/review passthrough tools
(loose all-`Any` Structs) read their args as Structs.

Each tool is compared old-vs-new against a verbatim pre-seam copy
(`tests/support/tools_pre_seam_435.py`): the recorded `ToolCall.args` from `parse_tool_call`, and the
body outcome (the encoded `ToolResult` payload, or the exception type and text) plus every call the
body made to what it fronts. The passthrough tools run wrong-shape inputs (a stringified number
where the body coerces, a bare string, a malformed field), the class sprint 434's strict typing broke.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import msgspec
import pytest
from msgspec import Struct

from substrate.topologies.runs import hold
from substrate.topologies.runs import build as new_build
from substrate.topologies.runs import review as new_review
from substrate.topologies.runs.build import BuildArgs, Card
from substrate.topologies.runs.hold import RunArgs, make_run_tool
from substrate.topologies.runs.review import ReviewArgs
from substrate.topologies.session import skills as new_skills
from substrate.topologies.session.skills import SkillArgs
from substrate.topologies.tool_loop.tools import (
    Tool,
    _schema_for,
    args_schema,
    decode_args,
    ollama_tools,
    parse_tool_call,
    required_params,
)
from tests.support import tools_pre_seam_435 as old
from tests.support.tool_bytes import outcome, run_decoded


def _calls(name: str, named: dict[str, Any], suite: dict[str, Tool]) -> list[Any]:
    kind, (called, args) = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    assert kind == "tool" and called == name
    return list(args)


def _both(
    name: str,
    named: dict[str, Any],
    old_suite: dict[str, Tool],
    new_suite: dict[str, Tool],
) -> tuple[list[Any], list[Any]]:
    """The recorded positional list for `named` from the old and the new suite: byte-identical."""
    old_args, new_args = _calls(name, named, old_suite), _calls(name, named, new_suite)
    assert msgspec.json.encode(old_args) == msgspec.json.encode(new_args), (name, named)
    return old_args, new_args


def _new_outcome(tool: Tool, args: list[Any]) -> tuple[str, str]:
    return outcome(lambda a: run_decoded(tool, a), list(args))


def _old_outcome(tool: Tool, args: list[Any]) -> tuple[str, str]:
    return outcome(tool.run, list(args))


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
        "run": make_run_tool("s"),
        "build": new_build.make_build_tool(lambda c, _x: ("r", "b"), tmp_path),
        "review": new_review.make_review_tool(lambda t, s, f, _x: []),
    }
    old_suite = {
        "run": old.make_run_tool("s"),
        "build": old.make_build_tool(lambda c: ("r", "b"), tmp_path),
        "review": old.make_review_tool(lambda t, s, f: []),
    }
    for name, tool in suite.items():
        assert tool.args_type is not None
        assert tool.schema is old_suite[name].schema  # the same dict object, untouched
        assert tool.schema is not None and tool.schema["x-args-passthrough"] is True
        assert _schema_for(name, suite) == old_suite[name].schema
        assert list(tool.schema["properties"]) == list(tool.args_type.__struct_fields__)
    shown = {t["function"]["name"]: t["function"]["parameters"] for t in ollama_tools(suite)}
    old_shown = {
        t["function"]["name"]: t["function"]["parameters"] for t in ollama_tools(old_suite)
    }
    assert msgspec.json.encode(shown) == msgspec.json.encode(old_shown)


# ---------------------------------------------------------------- skill


def _skill_repo(tmp_path: Path) -> Path:
    d = tmp_path / ".substrate" / "skills" / "polish"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: polish\ndescription: tidy prose\n---\nbody\n")
    return tmp_path


def test_skill_schema_is_the_args_schema(tmp_path: Path) -> None:
    tool = new_skills.make_skill_tool(_skill_repo(tmp_path))
    assert tool.args_type is SkillArgs
    assert tool.schema is not None
    assert args_schema(SkillArgs) == tool.schema == old.make_skill_tool(tmp_path).schema
    suite = {"skill": tool}
    assert _schema_for("skill", suite) == tool.schema
    shown = next(t["function"]["parameters"] for t in ollama_tools(suite))
    assert msgspec.json.encode(shown) == msgspec.json.encode(tool.schema)
    assert tool.describe == old.make_skill_tool(tmp_path).describe


@pytest.mark.parametrize(
    "named",
    [
        {"name": "polish"},
        {"name": "nope"},
        {"name": "../escape"},  # check_path_component refuses
        {"name": ""},
        {"name": 5},  # a stringified/wrong-type name: the body's str() owns it
        {"name": None},
        {"name": ["polish"]},
    ],
)
def test_skill_bytes_identical(tmp_path: Path, named: dict[str, Any]) -> None:
    repo = _skill_repo(tmp_path)
    old_suite = {"skill": old.make_skill_tool(repo)}
    new_suite = {"skill": new_skills.make_skill_tool(repo)}
    old_args, new_args = _both("skill", named, old_suite, new_suite)
    assert _new_outcome(new_suite["skill"], new_args) == _old_outcome(old_suite["skill"], old_args)


def test_skill_bare_list_and_missing_name(tmp_path: Path) -> None:
    repo = _skill_repo(tmp_path)
    old_tool, new_tool = old.make_skill_tool(repo), new_skills.make_skill_tool(repo)
    assert _new_outcome(new_tool, ["polish"]) == _old_outcome(old_tool, ["polish"])
    # No name: the loop reports the missing argument before any body runs (`required_params`),
    # identically for both; the old body's own `name is required` guard was unreachable there.
    suite, old_suite = {"skill": new_tool}, {"skill": old_tool}
    assert required_params("skill", suite) == required_params("skill", old_suite) == ["name"]
    assert _calls("skill", {}, suite) == _calls("skill", {}, old_suite) == []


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


_RUN_NAMED: list[dict[str, Any]] = [
    {"run_id": "r1", "action": "stop"},
    {"run_id": "r1", "action": "replay"},
    {"run_id": "r1", "action": "events"},
    {"run_id": "r1", "action": "events", "from_seq": 3, "limit": 2},  # next-pointer branch
    {"run_id": "r1", "action": "events", "from_seq": "3", "limit": "5"},  # stringified numbers
    {"run_id": "r1", "action": "events", "limit": "many"},  # int() ValueError text
    {"run_id": "r1", "action": "events", "from_seq": [1]},  # int() TypeError text
    {"run_id": "r1", "action": "events", "from_seq": None},
    {"run_id": "r1", "action": "events", "limit": None},
    {"run_id": "r1", "action": "events", "limit": 2.9},
    {"run_id": "r1", "action": "events", "limit": True},
    {"run_id": "r1", "action": "pause"},  # not an action
    {"run_id": "r1", "action": 5},
    {"run_id": "r1", "action": None},  # str(None) == "None"
    {"run_id": "r1", "action": ["stop"]},
    {"run_id": "r1"},  # no action
    {"action": "stop"},  # no run_id: str default ""
    {"run_id": None, "action": "stop"},  # str(None) == "None"
    {"run_id": 7, "action": "stop"},
    {"run_id": "missing", "action": "stop"},  # KeyError -> the listing text
    {"run_id": "missing", "action": "events"},
    {"run_id": "missing", "action": "replay"},
    {"run_id": "r1", "action": "stop", "unknown": 1},  # an unknown key is dropped
    {},
]
# The raw lists a caller (not the loop) can hand a body: a bare string, nothing, a non-dict first item.
_RUN_RAW: list[list[Any]] = [["stop"], [], [5], [["x"]], [None], [{}]]


@pytest.mark.parametrize("named", _RUN_NAMED, ids=lambda n: str(n))
def test_run_bytes_identical(monkeypatch: pytest.MonkeyPatch, named: dict[str, Any]) -> None:
    old_t, new_t = old.make_run_tool("s_owner"), make_run_tool("s_owner")
    old_args, new_args = _both("run", named, {"run": old_t}, {"run": new_t})
    old_table, new_table = _FakeTable(), _FakeTable()
    monkeypatch.setattr(hold, "TABLE", old_table)
    expected = _old_outcome(old_t, old_args)
    monkeypatch.setattr(hold, "TABLE", new_table)
    assert _new_outcome(new_t, new_args) == expected
    assert new_table.calls == old_table.calls


@pytest.mark.parametrize("raw", _RUN_RAW, ids=lambda r: repr(r))
def test_run_raw_lists_identical(monkeypatch: pytest.MonkeyPatch, raw: list[Any]) -> None:
    old_t, new_t = old.make_run_tool("s_owner"), make_run_tool("s_owner")
    old_table, new_table = _FakeTable(), _FakeTable()
    monkeypatch.setattr(hold, "TABLE", old_table)
    expected = _old_outcome(old_t, raw)
    monkeypatch.setattr(hold, "TABLE", new_table)
    assert _new_outcome(new_t, raw) == expected
    assert new_table.calls == old_table.calls


# ---------------------------------------------------------------- build


def _build_pair(
    root: Path,
) -> tuple[Tool, Tool, list[Card], list[Card]]:
    old_cards: list[Card] = []
    new_cards: list[Card] = []
    old_t = old.make_build_tool(lambda c: old_cards.append(c) or ("r", "build/r"), root)
    new_t = new_build.make_build_tool(lambda c, _x: new_cards.append(c) or ("r", "build/r"), root)
    return old_t, new_t, old_cards, new_cards


_BUILD_NAMED: list[dict[str, Any]] = [
    {"task": "add b.txt"},
    {"task": "  padded  "},
    {"task": "t", "files": ["a.py", "b.py"], "read_first": ["c.py"], "notes": " n "},
    {"task": "t", "files": "a.py"},  # a string where a list is expected: iterated by character
    {"task": "t", "files": 5},  # not iterable: TypeError text
    {"task": "t", "files": [1, None]},  # str() of each element
    {"task": "t", "read_first": {"k": 1}},  # a dict iterates its keys
    {"task": "t", "files": None, "read_first": None},
    {"task": "t", "notes": 7},  # str(7)
    {"task": "t", "notes": None},
    {"task": "t", "card": "## scope\ncard text"},
    {"task": "t", "card": 12},
    {"task": "t", "card_file": "card.md"},  # a real file in the workspace
    {"task": "t", "card_file": "../outside.md"},  # refused: outside the workspace
    {"task": "t", "card_file": "absent.md"},  # FileNotFoundError text
    {"task": "t", "card_file": "  card.md  "},  # stripped
    {"task": "t", "card_file": 5},  # str(5) -> a file name
    {"task": "t", "card": "kept?", "card_file": "card.md"},  # card_file wins
    {"task": 5},  # str(5)
    {"task": 0},  # `0 or ""` -> empty -> refused
    {"task": ""},
    {"task": None},
    {"task": ["a", "b"]},  # str(list)
    {"task": "   "},
    {"files": ["x"]},  # no task
    {"task": "t", "unknown": 1},
    {},
]
# A bare string is the task. (A bare falsy NON-string first item, `[0]` or `[[]]`, is the one raw-list
# input that differs: `card_from_form` reads `form.get("task") or ""`, and the Struct cannot tell a
# bare `0` from `{"task": 0}`. The loop never produces it: a passthrough call is always `[dict]`.)
_BUILD_RAW: list[list[Any]] = [["add c.txt"], [], ["  "], [[1]], ["0"]]


def _prep_build_root(tmp_path: Path) -> Path:
    root = tmp_path / "sub"
    root.mkdir()
    (root / "card.md").write_text("## scope\nadd d.txt\n")
    (tmp_path / "outside.md").write_text("no")
    return root


@pytest.mark.parametrize("named", _BUILD_NAMED, ids=lambda n: str(n))
def test_build_bytes_identical(tmp_path: Path, named: dict[str, Any]) -> None:
    root = _prep_build_root(tmp_path)
    old_t, new_t, old_cards, new_cards = _build_pair(root)
    old_args, new_args = _both("build", named, {"build": old_t}, {"build": new_t})
    assert _new_outcome(new_t, new_args) == _old_outcome(old_t, old_args)
    assert new_cards == old_cards


@pytest.mark.parametrize("raw", _BUILD_RAW, ids=lambda r: repr(r))
def test_build_raw_lists_identical(tmp_path: Path, raw: list[Any]) -> None:
    root = _prep_build_root(tmp_path)
    old_t, new_t, old_cards, new_cards = _build_pair(root)
    assert _new_outcome(new_t, raw) == _old_outcome(old_t, raw)
    assert new_cards == old_cards


# ---------------------------------------------------------------- review


def _review_pair() -> tuple[Tool, Tool, list[tuple[str, list[str], str]], list[Any]]:
    old_seen: list[tuple[str, list[str], str]] = []
    new_seen: list[tuple[str, list[str], str]] = []

    def start_old(t: str, s: list[str], f: str) -> list[str]:
        old_seen.append((t, s, f))
        return [f"r-{x}" for x in s]

    def start_new(t: str, s: list[str], f: str, _x: object = None) -> list[str]:
        new_seen.append((t, s, f))
        return [f"r-{x}" for x in s]

    return (
        old.make_review_tool(start_old),
        new_review.make_review_tool(start_new),
        old_seen,
        new_seen,
    )


_REVIEW_NAMED: list[dict[str, Any]] = [
    {"target": "feature"},
    {"target": "main..x", "styles": ["design"], "focus": "names"},
    {"target": "t", "styles": ["defects", "security"]},
    {"target": "t", "styles": "design"},  # a string: iterated by character
    {"target": "t", "styles": [1, 2]},  # str() of each
    {"target": "t", "styles": []},  # empty -> the default style
    {"target": "t", "styles": None},
    {"target": "t", "styles": 5},  # not iterable: TypeError text
    {"target": "t", "styles": {"a": 1}},
    {"target": "t", "focus": 7},
    {"target": "t", "focus": None},  # str(None) == "None"
    {"target": 5},
    {"target": None},  # str(None) == "None": not empty, so it starts
    {"target": ["a.py", "b.py"]},
    {"target": "   "},
    {"target": ""},
    {"styles": ["design"]},  # no target
    {"target": "t", "unknown": 1},
    {},
]
# (A bare `[None]` differs, as for build: `decode_args` skips a `None` element so the field default
# applies, where the old body read `str(None)`. The loop never produces it.)
_REVIEW_RAW: list[list[Any]] = [["feature"], [], ["  "], [5], [["a"]]]


@pytest.mark.parametrize("named", _REVIEW_NAMED, ids=lambda n: str(n))
def test_review_bytes_identical(named: dict[str, Any]) -> None:
    old_t, new_t, old_seen, new_seen = _review_pair()
    old_args, new_args = _both("review", named, {"review": old_t}, {"review": new_t})
    assert _new_outcome(new_t, new_args) == _old_outcome(old_t, old_args)
    assert new_seen == old_seen


@pytest.mark.parametrize("raw", _REVIEW_RAW, ids=lambda r: repr(r))
def test_review_raw_lists_identical(raw: list[Any]) -> None:
    old_t, new_t, old_seen, new_seen = _review_pair()
    assert _new_outcome(new_t, raw) == _old_outcome(old_t, raw)
    assert new_seen == old_seen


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
