# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a tool call is read from a model's message, native or written as JSON in its text."""

from pathlib import Path

import pytest

from substrate_tools.tool_arguments import parse_tool_call
from tests.support.tool_argument_suite import file_and_shell_tools

_SUITE = file_and_shell_tools(Path("."))


def _native(tool, **arguments):
    return {"content": "", "tool_calls": [{"function": {"name": tool, "arguments": arguments}}]}


def _text(content):
    return {"content": content, "tool_calls": None}


@pytest.mark.parametrize(
    ("message", "call"),
    [
        (
            _native("write_file", path="/tmp/hi.txt", text="hello world"),
            ("write_file", ["/tmp/hi.txt", "hello world"]),
        ),
        (
            _native("edit_file", path="f.py", search="a", replace="b"),
            ("edit_file", ["f.py", "a", "b"]),
        ),
        (
            _text(
                '{\n  "name": "write_file",\n  "arguments": {\n    "path": "/tmp/hi.txt",\n'
                '    "text": "hello world"\n  }\n}'
            ),
            ("write_file", ["/tmp/hi.txt", "hello world"]),
        ),
        (
            _text('```json\n{"name": "list_dir", "arguments": {"path": "/etc"}}\n```'),
            ("list_dir", ["/etc"]),
        ),
        (
            _text(
                '{"name": "write_file", "arguments": {"path": "g.py", "text": "x"}}\n'
                '{"name": "grep", "arguments": {"regex": "x", "path": "g.py"}}'
            ),
            ("write_file", ["g.py", "x"]),
        ),
    ],
    ids=["native", "another native", "JSON", "JSON in a fence", "the first of two"],
)
def test_a_call_is_read_however_the_model_writes_it(message, call):
    assert parse_tool_call(message, _SUITE) == ("tool", call)


@pytest.mark.parametrize(
    "text", ["The result is 20.", '{"name": "rm_rf", "arguments": {"path": "/"}}']
)
def test_a_text_that_calls_no_tool_of_the_suite_is_an_answer(text):
    assert parse_tool_call(_text(text), _SUITE) == ("answer", text)
