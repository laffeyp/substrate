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
from substrate.agents.testing.tool_arguments import positional
from examples.tool_loop.calculator import CALCULATOR, Add, Mul
from substrate.agents.tools.file_tools import EditFile, Glob, Grep, ListDir, WriteFile
from substrate.agents.tools.image_tools import FetchUrlImage, ReadImage
from substrate.agents.tools.shell_tool import (
    BASH_DEFAULT_TIMEOUT_S,
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
)
from substrate.agents.tools.tool_arguments import required_parameters
from substrate.agents.tools.tool import as_boolean, positive_integer, resolve_path
from substrate.agents.tools.web_tools import WebFetch
from tests.support.tool_argument_suite import OWNER, TASKS, file_and_shell_tools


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
    # every built-in tool is migrated by sprint 433; a tool built without `args_type` (a
    # caller-composed tool) still gets the recorded list as given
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


def test_migrated_tools_carry_their_structs_and_no_other_tool_does() -> None:
    suite = file_and_shell_suite(
        Path("."), owner="test", tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )
    assert {n: t.args_type for n, t in suite.items() if t.args_type is not None} == {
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
    assert CALCULATOR["add"].args_type is Add and CALCULATOR["mul"].args_type is Mul


@pytest.mark.parametrize(
    "name",
    [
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


def test_decode_builds_each_struct_by_field_order() -> None:
    assert positional(Add, [2, 3]) == Add(2, 3)
    assert positional(Mul, ["2", "3"]) == Mul("2", "3")  # type: ignore[arg-type]
    assert positional(WebFetch, ["http://x"]) == WebFetch("http://x")
    assert positional(EditFile, ["p", "s", "r"]) == EditFile("p", "s", "r", False)
    assert positional(EditFile, ["p", "s", "r", None]) == EditFile("p", "s", "r", False)
    assert positional(EditFile, ["p", "s", "r", "false"]) == EditFile("p", "s", "r", "false")  # type: ignore[arg-type]
    assert positional(WriteFile, ["p", "t"]) == WriteFile("p", "t")
    assert positional(Bash, ["c"]) == Bash("c", 120.0, False)
    assert positional(Bash, ["c", None, True]) == Bash("c", 120.0, True)
    assert positional(Bash, ["c", 0]) == Bash("c", 0, False)  # unvalidated: the body owns the range
    assert positional(BashOutput, ["t"]) == BashOutput("t", 0, 0)
    assert positional(BashOutput, ["t", None, 7]) == BashOutput("t", 0, 7)
    assert positional(BashStop, ["t"]) == BashStop("t")
    assert positional(BashTasks, []) == BashTasks()
    assert Bash("c").timeout_s == BASH_DEFAULT_TIMEOUT_S


def test_kept_coercion_helpers_still_live_in_tools() -> None:
    assert as_boolean("false") is False and as_boolean("true") is True
    assert positive_integer("3", "offset", 1) == 3
    assert resolve_path(Path("/w"), "a") == Path("/w/a")


def test_underspecified_calls_are_stopped_before_any_body_runs(tmp_path: Path) -> None:
    """The loop's `required_parameters` check (`tool_loop/__init__.py`) answers a call with too few
    positional args before the body runs, so a missing required field never reaches a Struct."""
    suite = {
        **CALCULATOR,
        **file_and_shell_suite(
            tmp_path, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
        ),
    }
    underspecified = {
        "edit_file": {"path": "p", "search": "s"},
        "write_file": {"path": "p"},
        "bash_stop": {},
        "web_fetch": {},
        "add": {"a": 1},
        "mul": {},
    }
    for name, named in underspecified.items():
        kind, (_, args) = parse_tool_call(
            {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
        )
        assert kind == "tool", name
        if len(args) == 1 and isinstance(args[0], dict) and ARGUMENT_ERROR_KEY in args[0]:
            continue  # reported by the loop as an argument error
        assert required_parameters(name, suite)[len(args) :], name


def test_positive_int_defaults_and_rejects() -> None:
    assert positive_integer(None, "limit", 20) == 20
    assert positive_integer("5", "limit", 20) == 5
    for bad in (0, -1, "x"):
        with pytest.raises(ValueError, match="limit must be"):
            positive_integer(bad, "limit", 20)
