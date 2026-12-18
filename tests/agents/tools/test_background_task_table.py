# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the bash task table: one table per suite, its folder, and the output files it keeps."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate.tools.background_tasks import TaskTable
from substrate.installation.home import substrate_home
from substrate.tools.suite import file_and_shell_suite
from tests.support.shell_exclusions import SHELL_EXCLUSIONS
from substrate.testing_support.background_task_start import start_background_task


def _suite(tmp_path: Path) -> tuple[dict[str, Any], TaskTable, Path]:
    folder = tmp_path / "bash"
    tasks = TaskTable(folder)
    suite = file_and_shell_suite(
        tmp_path, owner="o", tasks=tasks, environment_exclusions=SHELL_EXCLUSIONS
    )
    return suite, tasks, folder


def _files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file())


def test_two_suites_built_with_their_own_tables_do_not_share_tasks(tmp_path: Path) -> None:
    one, two = (
        file_and_shell_suite(
            tmp_path,
            owner="o",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SHELL_EXCLUSIONS,
        ),
        file_and_shell_suite(
            tmp_path,
            owner="o",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SHELL_EXCLUSIONS,
        ),
    )
    task_id = start_background_task(one)
    try:
        with pytest.raises(KeyError):
            two["bash_output"].run(two["bash_output"].args_type(task_id))
    finally:
        one["bash_stop"].run(one["bash_stop"].args_type(task_id))


def test_a_table_needs_its_folder_and_every_stop_needs_its_reason(tmp_path: Path) -> None:
    with pytest.raises(TypeError):
        TaskTable()  # type: ignore[call-arg]
    tasks = TaskTable(tmp_path / "bash")
    with pytest.raises(TypeError):
        tasks.stop_owner("o")  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        tasks.stop_all()  # type: ignore[call-arg]


def test_a_table_writes_under_the_folder_it_is_given(tmp_path: Path) -> None:
    suite, tasks, folder = _suite(tmp_path)
    task_id = start_background_task(suite)
    try:
        task = tasks.get("o", task_id)
        assert task.stdout_file.parent.parent == folder
    finally:
        tasks.stop_all("test teardown")


def test_an_unknown_task_is_named_for_its_owner(tmp_path: Path) -> None:
    suite, _, _ = _suite(tmp_path)
    with pytest.raises(KeyError) as raised:
        suite["bash_output"].run(suite["bash_output"].args_type("bg_nope"))
    assert "no background task 'bg_nope' for this owner" in raised.value.args[0]


def test_a_foreground_call_leaves_no_output_files(tmp_path: Path) -> None:
    suite, _, folder = _suite(tmp_path)
    out = suite["bash"].run(suite["bash"].args_type("echo hi; echo err 1>&2"))
    assert out["stdout"] == "hi\n"
    assert _files(folder) == []


def test_a_timed_out_sleep_leaves_no_output_files(tmp_path: Path) -> None:
    suite, _, folder = _suite(tmp_path)
    out = suite["bash"].run(suite["bash"].args_type("sleep 30", timeout_s=0.2))
    assert out["timed_out"] is True
    assert _files(folder) == []


def test_a_call_moved_to_the_background_keeps_its_output_files(tmp_path: Path) -> None:
    suite, tasks, folder = _suite(tmp_path)
    out = suite["bash"].run(suite["bash"].args_type("echo seen; sleep 30", timeout_s=0.3))
    try:
        assert out["moved_to_background"] is True
        assert len(_files(folder)) == 2
        assert tasks.get("o", out["task_id"]).stdout_file.read_text() == "seen\n"
    finally:
        tasks.stop_all("test teardown")


def test_a_call_whose_stdout_was_cut_keeps_the_file_its_marker_names(tmp_path: Path) -> None:
    suite, _, folder = _suite(tmp_path)
    out = suite["bash"].run(suite["bash"].args_type("seq 1 12000; echo err 1>&2"))
    assert "the whole output is in " in str(out["stdout"])
    assert [p.suffix for p in _files(folder)] == [".out"]
