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

from substrate.topologies.tool_loop.tools import (
    _MAX_READ_LINES,
    _TOOL_SCHEMAS,
    ARG_ERROR_KEY,
    CALCULATOR,
    ReadFile,
    Tool,
    _resolve,
    args_schema,
    decode_args,
    full_suite,
    ollama_tools,
    parse_tool_call,
    positive_int,
)


def _old_read_file(root: Path, a: list[Any]) -> str:
    """The pre-seam list-taking body, verbatim, as the byte reference."""
    path = _resolve(root, a[0])
    offset = positive_int(a[1] if len(a) > 1 else None, "offset", 1)
    limit = positive_int(a[2] if len(a) > 2 else None, "limit", _MAX_READ_LINES)
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return "(file is empty)"
    start = max(offset, 1)
    window = lines[start - 1 : start - 1 + max(limit, 0)]
    if not window:
        return f"(no lines at offset {start}; the file has {len(lines)} line(s))"
    out = [f"{start + i}\t{line}" for i, line in enumerate(window)]
    shown_end = start - 1 + len(window)
    if shown_end < len(lines):
        out.append(
            f"… {len(lines) - shown_end} more line(s); read_file(path, {shown_end + 1}) for the rest"
        )
    return "\n".join(out)


def _outcome(fn: Any, args: Any) -> tuple[str, str]:
    try:
        return "ok", msgspec.json.encode(fn(args)).decode()
    except Exception as e:  # noqa: BLE001 - the loop records str(e); compare the type and text
        return type(e).__name__, str(e)


def _cases(p: str) -> list[tuple[str, dict[str, Any], list[Any]]]:
    return [
        ("path", {"path": p}, [p]),
        ("path+offset", {"path": p, "offset": 3}, [p, 3]),
        ("path+offset+limit", {"path": p, "offset": 2, "limit": 3}, [p, 2, 3]),
        ("offset absent", {"path": p, "limit": 2}, [p, None, 2]),
        ("offset zero", {"path": p, "offset": 0}, [p, 0]),
        ("limit zero", {"path": p, "limit": 0}, [p, None, 0]),
        ("offset stringified", {"path": p, "offset": "2"}, [p, "2"]),
        ("offset junk", {"path": p, "offset": "abc"}, [p, "abc"]),
        ("path null", {"path": None}, [None]),
        ("past eof", {"path": p, "offset": 99}, [p, 99]),
    ]


def test_recorded_args_and_result_bytes_identical_to_the_list_body(tmp_path: Path) -> None:
    f = tmp_path / "f.txt"
    f.write_text("".join(f"line{i}\n" for i in range(1, 8)), encoding="utf-8")
    suite = full_suite(tmp_path)
    tool = suite["read_file"]
    assert tool.args_type is ReadFile
    for label, named, expected_args in _cases(str(f)):
        kind, (name, args) = parse_tool_call(
            {"tool_calls": [{"function": {"name": "read_file", "arguments": named}}]}, suite
        )
        assert kind == "tool" and name == "read_file", label
        assert args == expected_args, label  # the recorded list is the positional list, unchanged
        recorded = msgspec.json.encode(args)
        old = _outcome(lambda a: _old_read_file(tmp_path, a), list(args))
        new = _outcome(lambda a: tool.run(decode_args(tool, a)), list(args))
        assert new == old, (label, old, new)
        assert msgspec.json.encode(args) == recorded, label  # decode did not mutate the record


def test_offset_zero_error_text_is_positive_ints(tmp_path: Path) -> None:
    f = tmp_path / "f.txt"
    f.write_text("a\nb\n", encoding="utf-8")
    tool = full_suite(tmp_path)["read_file"]
    kind, text = _outcome(lambda a: tool.run(decode_args(tool, a)), [str(f), 0])
    assert (kind, text) == ("ValueError", "offset must be >= 1 (got 0); omit it for 1")


def test_unknown_key_stays_the_recorded_arg_error(tmp_path: Path) -> None:
    suite = full_suite(tmp_path)
    kind, (name, args) = parse_tool_call(
        {
            "tool_calls": [
                {"function": {"name": "read_file", "arguments": {"path": "x", "bogus": 1}}}
            ]
        },
        suite,
    )
    assert kind == "tool" and name == "read_file"
    assert list(args[0]) == [ARG_ERROR_KEY] and len(args) == 1
    assert decode_args(suite["read_file"], args) is args  # the sentinel is never decoded


def test_none_skips_only_optional_fields() -> None:
    tool = full_suite(".")["read_file"]
    assert decode_args(tool, ["p", None, None]) == ReadFile("p")
    assert decode_args(tool, [None]) == ReadFile(None)  # type: ignore[arg-type]
    assert decode_args(tool, ["p", "2", 3, "extra"]) == ReadFile("p", "2", 3)  # type: ignore[arg-type]


def test_unmigrated_tool_gets_the_list_unchanged() -> None:
    args = [1, 2]
    for t in CALCULATOR.values():
        assert t.args_type is None
        assert decode_args(t, args) is args
    others = [t for n, t in full_suite(".").items() if n != "read_file"]
    assert others and all(t.args_type is None for t in others)


def test_passthrough_dict_goes_to_msgspec_convert() -> None:
    class Opts(msgspec.Struct, frozen=True):
        model: str = "m"
        timeout_seconds: int = 5

    t = Tool("x", "x", True, lambda a: a, schema={"x-args-passthrough": True}, args_type=Opts)
    assert decode_args(t, [{"timeout_seconds": 9}]) == Opts(timeout_seconds=9)


def test_read_file_schema_matches_the_literal_and_is_dereferenced() -> None:
    derived = args_schema(ReadFile)
    assert derived == _TOOL_SCHEMAS["read_file"]
    flat = msgspec.json.encode(derived).decode()
    assert "$ref" not in flat and "$defs" not in flat and "title" not in flat
    assert list(derived["properties"]) == ["path", "offset", "limit"]
    # what the model is shown is byte-identical to the literal's
    suite = full_suite(".")
    shown = next(
        t["function"]["parameters"]
        for t in ollama_tools(suite)
        if t["function"]["name"] == "read_file"
    )
    assert msgspec.json.encode(shown) == msgspec.json.encode(_TOOL_SCHEMAS["read_file"])


@pytest.mark.parametrize("default", [1])
def test_defaults_match_the_pre_seam_defaults(default: int) -> None:
    assert ReadFile("p").offset == default
    assert ReadFile("p").limit == _MAX_READ_LINES
