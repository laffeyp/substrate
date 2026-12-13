# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 435 — the skill tool (typed `SkillArgs`) and the run/build/review passthrough tools
(loose all-`Any` Structs) read their args as Structs.

For each tool the tables pin what the pre-seam list body produced: the recorded `ToolCall.args` from
`parse_tool_call`, and the body outcome (the decoded `ToolResult` payload, or the exception type and
text) plus every call the body made to what it fronts. The passthrough tools run wrong-shape inputs
(a stringified number where the body coerces, a bare string, a malformed field), the class sprint
434's strict typing broke.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import msgspec
import pytest
from msgspec import Struct

from substrate.session.runs import build as new_build
from substrate.session.runs import review as new_review
from substrate.session.runs.build import BuildArgs, Card
from substrate.session.runs.hold import RunArgs, make_run_tool
from substrate.session.runs.review import ReviewArgs
from substrate.agents.tools.tool import Tool
from substrate.agents.tools.tool_arguments import decode_arguments, ollama_tools, schema_for
from tests.support.tool_bytes import mask_root

from tests.support.tool_argument_calls import decoded_outcome, recorded_arguments
from tests.support.tool_argument_tables import pair, table_rows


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
    def passthrough_suite() -> dict[str, Tool]:
        return {
            "run": make_run_tool("s", _FakeTable()),
            "build": new_build.make_build_tool(lambda c, _x: ("r", "b"), tmp_path),
            "review": new_review.make_review_tool(lambda t, s, f, _x: []),
        }

    suite = passthrough_suite()
    own = {name: tool.schema for name, tool in passthrough_suite().items()}
    for name, tool in suite.items():
        assert tool.args_type is not None
        assert tool.schema is own[name]
        assert tool.schema is not None and tool.schema["x-args-passthrough"] is True
        assert schema_for(name, suite) == own[name]
        assert list(tool.schema["properties"]) == list(tool.args_type.__struct_fields__)
    shown = {t["function"]["name"]: t["function"]["parameters"] for t in ollama_tools(suite)}
    assert msgspec.json.encode(shown) == msgspec.json.encode(own)


def _tuples(value: Any) -> list[tuple[Any, ...]]:
    return [tuple(item) for item in value]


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


# The raw lists a caller (not the loop) can hand a body: a bare string, nothing, a non-dict first
# item. The raw lists a caller (not the loop) can hand a body: a bare string, nothing, a non-dict
# first item.
_RUN_CASES = table_rows("skill_and_runs", "run_cases", result=pair, calls=_tuples)

_RUN_RAW_CASES = table_rows("skill_and_runs", "run_raw_cases", result=pair, calls=_tuples)


@pytest.mark.parametrize(
    ("named", "result", "calls"), _RUN_CASES, ids=[str(c[0]) for c in _RUN_CASES]
)
def test_run_pinned(named: dict[str, Any], result: Any, calls: list[tuple[Any, ...]]) -> None:
    table = _FakeTable()
    tool = make_run_tool("s_owner", table)
    assert recorded_arguments("run", named, {"run": tool}) == [named]
    assert decoded_outcome(tool, [named]) == result
    assert table.calls == calls


@pytest.mark.parametrize(
    ("raw", "result", "calls"), _RUN_RAW_CASES, ids=[repr(c[0]) for c in _RUN_RAW_CASES]
)
def test_run_raw_lists_pinned(raw: list[Any], result: Any, calls: list[tuple[Any, ...]]) -> None:
    table = _FakeTable()
    assert decoded_outcome(make_run_tool("s_owner", table), raw) == result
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


# A bare string is the task. (A bare falsy NON-string first item, `[0]` or `[[]]`, is the one
# raw-list input that differs: `card_from_form` reads `form.get("task") or ""`, and the Struct
# cannot tell a bare `0` from `{"task": 0}`. The loop never produces it: a passthrough call is
# always `[dict]`.)
_BUILD_CASES = table_rows("skill_and_runs", "build_cases", result=pair)

_BUILD_RAW_CASES = table_rows("skill_and_runs", "build_raw_cases", result=pair)


@pytest.mark.parametrize(
    ("named", "result", "cards"), _BUILD_CASES, ids=[str(c[0]) for c in _BUILD_CASES]
)
def test_build_pinned(
    tmp_path: Path, named: dict[str, Any], result: Any, cards: list[dict[str, Any]]
) -> None:
    root = _prep_build_root(tmp_path)
    tool, started = _build_tool(root)
    assert recorded_arguments("build", named, {"build": tool}) == [named]
    assert mask_root(decoded_outcome(tool, [named]), root) == result
    assert [msgspec.to_builtins(c) for c in started] == cards


@pytest.mark.parametrize(
    ("raw", "result", "cards"), _BUILD_RAW_CASES, ids=[repr(c[0]) for c in _BUILD_RAW_CASES]
)
def test_build_raw_lists_pinned(
    tmp_path: Path, raw: list[Any], result: Any, cards: list[dict[str, Any]]
) -> None:
    root = _prep_build_root(tmp_path)
    tool, started = _build_tool(root)
    assert mask_root(decoded_outcome(tool, raw), root) == result
    assert [msgspec.to_builtins(c) for c in started] == cards


# ---------------------------------------------------------------- review


def _review_tool() -> tuple[Tool, list[tuple[str, list[str], str]]]:
    seen: list[tuple[str, list[str], str]] = []

    def start(t: str, s: list[str], f: str, _x: object = None) -> list[str]:
        seen.append((t, s, f))
        return [f"r-{x}" for x in s]

    return new_review.make_review_tool(start), seen


# (A bare `[None]` differs, as for build: `decode_arguments` skips a `None` element
# so the field default
# applies, where the old body read `str(None)`. The loop never produces it.)
_REVIEW_CASES = table_rows("skill_and_runs", "review_cases", result=pair, seen=_tuples)

_REVIEW_RAW_CASES = table_rows("skill_and_runs", "review_raw_cases", result=pair, seen=_tuples)


@pytest.mark.parametrize(
    ("named", "result", "seen"), _REVIEW_CASES, ids=[str(c[0]) for c in _REVIEW_CASES]
)
def test_review_pinned(
    named: dict[str, Any], result: Any, seen: list[tuple[str, list[str], str]]
) -> None:
    tool, started = _review_tool()
    assert recorded_arguments("review", named, {"review": tool}) == [named]
    assert decoded_outcome(tool, [named]) == result
    assert started == seen


@pytest.mark.parametrize(
    ("raw", "result", "seen"), _REVIEW_RAW_CASES, ids=[repr(c[0]) for c in _REVIEW_RAW_CASES]
)
def test_review_raw_lists_pinned(
    raw: list[Any], result: Any, seen: list[tuple[str, list[str], str]]
) -> None:
    tool, started = _review_tool()
    assert decoded_outcome(tool, raw) == result
    assert started == seen


# ---------------------------------------------------------------- the decode seam is not changed


def test_a_bare_string_zips_into_the_first_field() -> None:
    assert decode_arguments(
        Tool("r", "", False, lambda a, ctx=None: a, args_type=RunArgs), ["s"]
    ) == RunArgs(run_id="s")
    assert decode_arguments(
        Tool(
            "b", "", False, lambda a, ctx=None: a, {"x-args-passthrough": True}, args_type=BuildArgs
        ),
        ["s"],
    ) == BuildArgs(task="s")
    assert decode_arguments(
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
