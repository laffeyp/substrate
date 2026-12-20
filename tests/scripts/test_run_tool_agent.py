# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the two tool suites of the script that the guide of the tool loop names."""

from scripts.run_tool_agent import read_only_suite, workspace_suite


def test_the_workspace_suite_reads_writes_and_runs_commands(tmp_path):
    assert {"bash", "write_file", "read_file"} <= workspace_suite(tmp_path).keys()


def test_the_read_only_suite_reads_and_changes_nothing(tmp_path):
    suite = read_only_suite(tmp_path)

    assert "read_file" in suite
    assert suite.keys().isdisjoint({"bash", "write_file", "edit_file"})
