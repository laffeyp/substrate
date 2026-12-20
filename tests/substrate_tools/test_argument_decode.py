# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each tool decodes its recorded positional arguments into its argument Struct."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate.testing_support.tool_arguments import (
    assert_schema_matches_literal,
    at_root,
    golden_tool_schema,
    mask_root,
    observe,
    outcome,
    positional,
)
from substrate_tools.calculator import Add, Mul
from substrate_tools.file_tools import (
    MAX_READ_LINES,
    EditFile,
    Glob,
    Grep,
    ListDir,
    ReadFile,
    WriteFile,
)
from substrate_tools.image_tools import FetchUrlImage, ReadImage
from substrate_tools.shell_tool import (
    BASH_DEFAULT_TIMEOUT_S,
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
)
from substrate_tools.tool import Tool
from substrate_tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    parse_tool_call,
    required_parameters,
)
from substrate_tools.web_tools import WebFetch
from tests.support.tool_argument_suite import every_tool, file_and_shell_tools
from tests.support.tool_schemas import GOLDEN_SCHEMAS


_READ_FILE_CASES = [
    (
        "path",
        {"path": "<root>/f.txt"},
        ["<root>/f.txt"],
        ("ok", "1\tline1\n2\tline2\n3\tline3\n4\tline4\n5\tline5\n6\tline6\n7\tline7"),
    ),
    (
        "path+offset",
        {"path": "<root>/f.txt", "offset": 3},
        ["<root>/f.txt", 3],
        ("ok", "3\tline3\n4\tline4\n5\tline5\n6\tline6\n7\tline7"),
    ),
    (
        "path+offset+limit",
        {"path": "<root>/f.txt", "offset": 2, "limit": 3},
        ["<root>/f.txt", 2, 3],
        ("ok", "2\tline2\n3\tline3\n4\tline4\n… 3 more line(s); read_file(path, 5) for the rest"),
    ),
    (
        "offset absent",
        {"path": "<root>/f.txt", "limit": 2},
        ["<root>/f.txt", None, 2],
        ("ok", "1\tline1\n2\tline2\n… 5 more line(s); read_file(path, 3) for the rest"),
    ),
    (
        "offset zero",
        {"path": "<root>/f.txt", "offset": 0},
        ["<root>/f.txt", 0],
        ("ValueError", "offset must be >= 1 (got 0); omit it for 1"),
    ),
    (
        "limit zero",
        {"path": "<root>/f.txt", "limit": 0},
        ["<root>/f.txt", None, 0],
        ("ValueError", "limit must be >= 1 (got 0); omit it for 2000"),
    ),
    (
        "offset stringified",
        {"path": "<root>/f.txt", "offset": "2"},
        ["<root>/f.txt", "2"],
        ("ok", "2\tline2\n3\tline3\n4\tline4\n5\tline5\n6\tline6\n7\tline7"),
    ),
    (
        "offset junk",
        {"path": "<root>/f.txt", "offset": "abc"},
        ["<root>/f.txt", "abc"],
        ("ValueError", "offset must be a whole number >= 1 (got 'abc'); omit it for 1"),
    ),
    (
        "path null",
        {"path": None},
        [None],
        ("FileNotFoundError", "[Errno 2] No such file or directory: '<root>/None'"),
    ),
    (
        "past eof",
        {"path": "<root>/f.txt", "offset": 99},
        ["<root>/f.txt", 99],
        ("ok", "(no lines at offset 99; the file has 7 line(s))"),
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _READ_FILE_CASES,
    ids=[case[0] for case in _READ_FILE_CASES],
)
def test_a_read_gives_its_recorded_arguments_and_result(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    (tmp_path / "f.txt").write_text("".join(f"line{i}\n" for i in range(1, 8)), encoding="utf-8")

    observed = observe(file_and_shell_tools(tmp_path), "read_file", at_root(named, tmp_path))

    assert mask_root(observed, tmp_path) == (args, result)


def test_a_read_from_offset_zero_is_refused_in_words_a_model_can_follow(tmp_path: Path) -> None:
    file = tmp_path / "f.txt"
    file.write_text("a\nb\n", encoding="utf-8")
    tool = file_and_shell_tools(tmp_path)["read_file"]

    refused = outcome(lambda args: tool.run(decode_arguments(tool, args), None), [str(file), 0])

    assert refused == ("ValueError", "offset must be >= 1 (got 0); omit it for 1")


def test_an_unknown_argument_stays_the_recorded_error(tmp_path: Path) -> None:
    suite = file_and_shell_tools(tmp_path)
    function = {"name": "read_file", "arguments": {"path": "x", "bogus": 1}}

    kind, (name, args) = parse_tool_call({"tool_calls": [{"function": function}]}, suite)

    assert (kind, name) == ("tool", "read_file")
    assert list(args[0]) == [ARGUMENT_ERROR_KEY] and len(args) == 1
    assert decode_arguments(suite["read_file"], args) is args


def test_a_null_gives_the_default_of_an_optional_argument_only(tmp_path: Path) -> None:
    tool = file_and_shell_tools(tmp_path)["read_file"]

    assert decode_arguments(tool, ["p", None, None]) == ReadFile("p")
    assert decode_arguments(tool, [None]) == ReadFile(None)  # type: ignore[arg-type]


def test_an_argument_past_the_last_is_left_out(tmp_path: Path) -> None:
    tool = file_and_shell_tools(tmp_path)["read_file"]

    decoded = decode_arguments(tool, ["p", "2", 3, "extra"])

    assert decoded == ReadFile("p", "2", 3)  # type: ignore[arg-type]


def test_a_tool_without_args_type_gets_the_list_unchanged() -> None:
    args = [1, 2]
    tool = Tool("x", "x", True, lambda given, ctx=None: given)

    assert decode_arguments(tool, args) is args


def test_a_tool_that_takes_names_gets_them_as_its_struct() -> None:
    class Options(msgspec.Struct, frozen=True):
        model: str = "m"
        timeout_seconds: int = 5

    tool = Tool(
        "x",
        "x",
        True,
        lambda given, ctx=None: given,
        schema={"x-args-passthrough": True},
        args_type=Options,
    )

    assert decode_arguments(tool, [{"timeout_seconds": 9}]) == Options(timeout_seconds=9)


def test_the_schema_of_read_file_is_the_recorded_one_in_the_order_of_its_fields() -> None:
    derived = arguments_schema(ReadFile)

    assert derived == golden_tool_schema(GOLDEN_SCHEMAS, "read_file")
    assert list(derived["properties"]) == ["path", "offset", "limit"]


def test_a_read_begins_at_line_one_and_stops_at_the_cap() -> None:
    assert ReadFile("p") == ReadFile("p", offset=1, limit=MAX_READ_LINES)


def test_every_tool_carries_its_own_struct(tmp_path: Path) -> None:
    assert {name: tool.args_type for name, tool in every_tool(tmp_path).items()} == {
        "add": Add,
        "mul": Mul,
        "read_file": ReadFile,
        "read_image": ReadImage,
        "fetch_url_image": FetchUrlImage,
        "list_dir": ListDir,
        "glob": Glob,
        "grep": Grep,
        "web_fetch": WebFetch,
        "edit_file": EditFile,
        "write_file": WriteFile,
        "bash": Bash,
        "bash_output": BashOutput,
        "bash_stop": BashStop,
        "bash_tasks": BashTasks,
    }


@pytest.mark.parametrize(
    "name",
    [
        "read_file",
        "edit_file",
        "write_file",
        "web_fetch",
        "bash",
        "bash_output",
        "bash_stop",
        "bash_tasks",
    ],
)
def test_schema_matches_the_literal(tmp_path: Path, name: str) -> None:
    assert_schema_matches_literal(GOLDEN_SCHEMAS, file_and_shell_tools(tmp_path), name)


@pytest.mark.parametrize(
    ("args", "decoded"),
    [
        ([2, 3], Add(2, 3)),
        (["2", "3"], Mul("2", "3")),  # type: ignore[arg-type]
        (["http://x"], WebFetch("http://x")),
        (["p", "s", "r"], EditFile("p", "s", "r", False)),
        (["p", "s", "r", None], EditFile("p", "s", "r", False)),
        (["p", "s", "r", "false"], EditFile("p", "s", "r", "false")),  # type: ignore[arg-type]
        (["p", "t"], WriteFile("p", "t")),
        (["c"], Bash("c", BASH_DEFAULT_TIMEOUT_S, False)),
        (["c", None, True], Bash("c", BASH_DEFAULT_TIMEOUT_S, True)),
        (["c", 0], Bash("c", 0, False)),
        (["t"], BashOutput("t", 0, 0)),
        (["t", None, 7], BashOutput("t", 0, 7)),
        (["t"], BashStop("t")),
        ([], BashTasks()),
    ],
)
def test_each_struct_is_built_by_the_order_of_its_fields(
    args: list[Any], decoded: msgspec.Struct
) -> None:
    assert positional(type(decoded), args) == decoded


def test_a_command_has_two_minutes_unless_it_is_given_a_time() -> None:
    assert Bash("c").timeout_s == BASH_DEFAULT_TIMEOUT_S == 120.0


@pytest.mark.parametrize(
    ("name", "named"),
    [
        ("edit_file", {"path": "p", "search": "s"}),
        ("write_file", {"path": "p"}),
        ("bash_stop", {}),
        ("web_fetch", {}),
        ("add", {"a": 1}),
        ("mul", {}),
    ],
)
def test_a_call_without_a_required_argument_is_seen_before_the_tool_runs(
    tmp_path: Path, name: str, named: dict[str, Any]
) -> None:
    suite = every_tool(tmp_path)
    function = {"name": name, "arguments": named}

    kind, (called, args) = parse_tool_call({"tool_calls": [{"function": function}]}, suite)

    assert (kind, called) == ("tool", name)
    assert required_parameters(name, suite)[len(args) :]
