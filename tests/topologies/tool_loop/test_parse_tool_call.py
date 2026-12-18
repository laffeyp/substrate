# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that parse_tool_call reads native tool calls and JSON tool calls in text."""

from tests.support.tool_loop import SUITE


def test_parse_tool_call_handles_native_toolcalls_and_json_in_content():
    from substrate.tools.tool_arguments import parse_tool_call

    expected = ("tool", ("write_file", ["/tmp/hi.txt", "hello world"]))

    llama = {
        "content": "",
        "tool_calls": [
            {
                "function": {
                    "name": "write_file",
                    "arguments": {"path": "/tmp/hi.txt", "text": "hello world"},
                }
            }
        ],
    }
    assert parse_tool_call(llama, SUITE) == expected

    qwen = {
        "content": '{\n  "name": "write_file",\n  "arguments": {\n    "path": "/tmp/hi.txt",\n    "text": "hello world"\n  }\n}',
        "tool_calls": None,
    }
    assert parse_tool_call(qwen, SUITE) == expected

    fenced = {
        "content": '```json\n{"name": "list_dir", "arguments": {"path": "/etc"}}\n```',
        "tool_calls": None,
    }
    assert parse_tool_call(fenced, SUITE) == ("tool", ("list_dir", ["/etc"]))

    edit = {
        "content": "",
        "tool_calls": [
            {
                "function": {
                    "name": "edit_file",
                    "arguments": {"path": "f.py", "search": "a", "replace": "b"},
                }
            }
        ],
    }
    assert parse_tool_call(edit, SUITE) == ("tool", ("edit_file", ["f.py", "a", "b"]))

    assert parse_tool_call({"content": "The result is 20.", "tool_calls": None}, SUITE) == (
        "answer",
        "The result is 20.",
    )
    assert parse_tool_call(
        {"content": '{"name": "rm_rf", "arguments": {"path": "/"}}', "tool_calls": None}, SUITE
    ) == ("answer", '{"name": "rm_rf", "arguments": {"path": "/"}}')

    batched = {
        "content": (
            '{"name": "write_file", "arguments": {"path": "g.py", "text": "x"}}\n'
            '{"name": "grep", "arguments": {"regex": "x", "path": "g.py"}}'
        ),
        "tool_calls": None,
    }
    assert parse_tool_call(batched, SUITE) == ("tool", ("write_file", ["g.py", "x"]))
