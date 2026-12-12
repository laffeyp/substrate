# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 431: the Tool[Args] decode seam. read_file reads a ReadFile Struct decoded from the
UNCHANGED recorded positional list; the recorded ToolCall.args, the ToolResult bytes, the error
text and the model-facing schema are identical to the pre-seam list-taking body."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import msgspec
import pytest
from substrate.agents.testing.tool_arguments import (
    assert_schema_matches_literal,
    golden_tool_schema,
    outcome,
)
from tests.support.tool_bytes import GOLDEN_SCHEMAS, at_root, mask_root, observe

from substrate.agents.tools.tool import Tool
from substrate.agents.tools.file_tools import MAX_READ_LINES, ReadFile
from substrate.agents.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    parse_tool_call,
)
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS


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
    ("label", "named", "args", "result"), _READ_FILE_CASES, ids=[c[0] for c in _READ_FILE_CASES]
)
def test_recorded_args_and_pinned_result(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    (tmp_path / "f.txt").write_text("".join(f"line{i}\n" for i in range(1, 8)), encoding="utf-8")
    suite = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )
    assert suite["read_file"].args_type is ReadFile
    assert mask_root(observe(suite, "read_file", at_root(named, tmp_path)), tmp_path) == (
        args,
        result,
    )


def test_offset_zero_error_text_is_positive_ints(tmp_path: Path) -> None:
    f = tmp_path / "f.txt"
    f.write_text("a\nb\n", encoding="utf-8")
    tool = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )["read_file"]
    kind, text = outcome(lambda a: tool.run(decode_arguments(tool, a)), [str(f), 0])
    assert (kind, text) == ("ValueError", "offset must be >= 1 (got 0); omit it for 1")


def test_unknown_key_stays_the_recorded_arg_error(tmp_path: Path) -> None:
    suite = file_and_shell_suite(
        tmp_path,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )
    kind, (name, args) = parse_tool_call(
        {
            "tool_calls": [
                {"function": {"name": "read_file", "arguments": {"path": "x", "bogus": 1}}}
            ]
        },
        suite,
    )
    assert kind == "tool" and name == "read_file"
    assert list(args[0]) == [ARGUMENT_ERROR_KEY] and len(args) == 1
    assert decode_arguments(suite["read_file"], args) is args  # the sentinel is never decoded


def test_none_skips_only_optional_fields() -> None:
    tool = file_and_shell_suite(
        Path("."),
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )["read_file"]
    assert decode_arguments(tool, ["p", None, None]) == ReadFile("p")
    assert decode_arguments(tool, [None]) == ReadFile(None)  # type: ignore[arg-type]
    expected = ReadFile("p", "2", 3)  # type: ignore[arg-type]
    assert decode_arguments(tool, ["p", "2", 3, "extra"]) == expected


def test_unmigrated_tool_gets_the_list_unchanged() -> None:
    # every built-in tool is migrated by sprint 433; a tool built without `args_type` (a caller-composed
    # tool) still gets the recorded list as given
    args = [1, 2]
    t = Tool("x", "x", True, lambda a, ctx=None: a)
    assert t.args_type is None
    assert decode_arguments(t, args) is args


def test_passthrough_dict_goes_to_msgspec_convert() -> None:
    class Opts(msgspec.Struct, frozen=True):
        model: str = "m"
        timeout_seconds: int = 5

    t = Tool(
        "x", "x", True, lambda a, ctx=None: a, schema={"x-args-passthrough": True}, args_type=Opts
    )
    assert decode_arguments(t, [{"timeout_seconds": 9}]) == Opts(timeout_seconds=9)


def test_read_file_schema_matches_the_literal_and_is_dereferenced() -> None:
    derived = arguments_schema(ReadFile)
    assert derived == golden_tool_schema(GOLDEN_SCHEMAS, "read_file")
    assert list(derived["properties"]) == ["path", "offset", "limit"]
    assert_schema_matches_literal(
        GOLDEN_SCHEMAS,
        file_and_shell_suite(
            Path("."),
            owner="test",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SUBSTRATE_LAUNCH_VARS,
        ),
        "read_file",
    )


@pytest.mark.parametrize("default", [1])
def test_read_file_defaults_are_offset_one_and_the_read_cap(default: int) -> None:
    assert ReadFile("p").offset == default
    assert ReadFile("p").limit == MAX_READ_LINES
