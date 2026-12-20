# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a tool that is run without a context, and one whose context cannot pass its output on."""

from substrate_tools.calculator import CALCULATOR
from substrate_tools.shell_tool import Bash, bash
from substrate_tools.tool import ToolContext
from substrate_tools.tool_arguments import decode_arguments
from tests.support.tool_argument_suite import OWNER, TASKS


def test_a_tool_runs_with_no_context():
    add = CALCULATOR["add"]

    assert add.run(decode_arguments(add, [2, 3])) == 5
    assert add.run(decode_arguments(add, [2, 3]), None) == 5


def test_a_report_that_fails_ends_the_reports_and_not_the_command(tmp_path):
    reported = []

    def fail(chunk, *, offset, eof):
        reported.append((chunk, offset, eof))
        raise RuntimeError("nobody listens")

    context = ToolContext(
        runtime=None,
        record_root=None,
        call_id="c0",
        report_progress=fail,
        on_cancel=lambda hook: None,
    )

    answer = bash(tmp_path, OWNER, TASKS, Bash(cmd="echo a; echo b; echo c"), context)

    assert (answer["stdout"], answer["exit"]) == ("a\nb\nc\n", 0)
    assert reported == [("a\n", 0, False)]


def test_a_command_runs_with_no_context(tmp_path):
    answer = bash(tmp_path, OWNER, TASKS, Bash(cmd="echo a; echo b; echo c"))

    assert answer["stdout"] == "a\nb\nc\n"
