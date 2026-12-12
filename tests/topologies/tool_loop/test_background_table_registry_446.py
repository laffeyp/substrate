# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Card 446 (inverted by card 503): the bash-task table is the daemon's, not a module global and not the registry's.

The invariant: the bash tools a session is built with and the end-of-session callback the owner
registers on the registry hold the SAME `TaskTable`, so a background task a session starts is
stopped when that session ends.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session import SessionEndRequested, UserMessage, session_topology
from substrate.session.registry import SessionManifest, SessionRegistry
from substrate.agents.tools import background_tasks
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS
from tests.support.session_build import session_config

_TABLES: list[TaskTable] = []


def _registry(
    tmp_path: Path, name: str, suites: dict[str, dict[str, Any]]
) -> tuple[SessionRegistry, TaskTable]:
    """A registry whose sessions are built with `file_and_shell_suite(tasks=tasks)` and whose
    session-end callback stops that same `tasks`, as the daemon wires them; each session's suite
    is kept in `suites` so the test can call its bash tools directly."""
    tasks = TaskTable(substrate_home() / "bash")

    def factory(m: SessionManifest, first: Any = None) -> Any:
        suite = file_and_shell_suite(
            Path(m.workspace),
            owner=m.session_id,
            tasks=tasks,
            environment_exclusions=SUBSTRATE_LAUNCH_VARS,
        )
        suites[m.session_id] = suite
        return session_topology(
            config=session_config(
                driver=DeterministicResponder(seed=0),
                tools={k: suite[k] for k in ("bash", "bash_output", "bash_stop", "bash_tasks")},
                turn_max_steps=4,
                session_id=m.session_id,
                workspace_path=m.workspace,
                first_turn_user_message=first,
                tasks=tasks,
            )
        )

    reg = SessionRegistry(base=tmp_path / name, session_topology_factory=factory)
    reg.register_on_session_end(lambda sid, because: tasks.stop_owner(sid, because))
    _TABLES.append(tasks)
    return reg, tasks


@pytest.fixture(autouse=True)
def _cleanup() -> Any:
    yield
    while _TABLES:
        _TABLES.pop().stop_all("test teardown")


def _open(reg: SessionRegistry, tmp_path: Path, sid: str) -> None:
    reg.create(
        session_id=sid,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path),
        workspace_shape="flat",
        bundle=None,
        seed="",
    )
    reg.turn_sync(
        sid, UserMessage(text="hi", turn_index=0, assembled_prompt="hi", slash_source="user")
    )


def _start(suite: dict[str, Any], cmd: str = "sleep 30") -> str:
    bash = suite["bash"]
    return str(bash.run(bash.args_type(cmd, run_in_background=True))["task_id"])


def test_the_module_global_is_gone(tmp_path: Path) -> None:
    assert not hasattr(background_tasks, "TABLE")
    assert not hasattr(SessionRegistry(base=tmp_path / "sessions"), "tasks")


def test_a_task_a_session_starts_is_stopped_when_the_session_ends(tmp_path: Path) -> None:
    suites: dict[str, dict[str, Any]] = {}
    reg, tasks = _registry(tmp_path, "sessions", suites)
    sid = "s_00000000000446e1"
    _open(reg, tmp_path, sid)
    task_id = _start(suites[sid])
    task = tasks.get(sid, task_id)
    assert task.poll() == "running"
    reg.turn_sync(sid, SessionEndRequested(session_id=sid, source="user"))
    assert task.poll() == "stopped" and task.stopped_because == "its session ended"


def test_a_task_a_session_starts_is_stopped_when_the_session_is_deleted(tmp_path: Path) -> None:
    suites: dict[str, dict[str, Any]] = {}
    reg, tasks = _registry(tmp_path, "sessions", suites)
    sid = "s_00000000000446d1"
    _open(reg, tmp_path, sid)
    task = tasks.get(sid, _start(suites[sid]))
    reg.delete(sid)
    assert task.poll() == "stopped" and task.stopped_because == "its session was deleted"


def test_bash_output_stop_and_tasks_reach_the_task_bash_started(tmp_path: Path) -> None:
    suites: dict[str, dict[str, Any]] = {}
    reg, tasks = _registry(tmp_path, "sessions", suites)
    sid = "s_00000000000446f1"
    _open(reg, tmp_path, sid)
    suite = suites[sid]
    task_id = _start(suite, "echo seen-446; sleep 30")
    listed = suite["bash_tasks"].run(suite["bash_tasks"].args_type())
    assert [t["task_id"] for t in listed] == [task_id]
    out = suite["bash_output"].run(suite["bash_output"].args_type(task_id))
    assert out["task_id"] == task_id and out["status"] == "running"
    stopped = suite["bash_stop"].run(suite["bash_stop"].args_type(task_id))
    assert stopped["status"] == "stopped" and stopped["stopped_because"] == "stopped with bash_stop"
    assert tasks.get(sid, task_id).describe()["status"] == "stopped"


def test_two_registries_hold_independent_tables(tmp_path: Path) -> None:
    suites_a: dict[str, dict[str, Any]] = {}
    suites_b: dict[str, dict[str, Any]] = {}
    reg_a, tasks_a = _registry(tmp_path, "a", suites_a)
    reg_b, tasks_b = _registry(tmp_path, "b", suites_b)
    assert tasks_a is not tasks_b
    sid = "s_00000000000446a1"  # the same session id in both: only the table tells them apart
    _open(reg_a, tmp_path, sid)
    _open(reg_b, tmp_path, sid)
    task_a = tasks_a.get(sid, _start(suites_a[sid]))
    assert tasks_b.tasks_of(sid) == []
    reg_b.turn_sync(sid, SessionEndRequested(session_id=sid, source="user"))
    assert task_a.poll() == "running", "ending the session in registry B left A's task alone"


def test_two_suites_built_with_their_own_tables_do_not_share_tasks(tmp_path: Path) -> None:
    one, two = (
        file_and_shell_suite(
            tmp_path,
            owner="o",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SUBSTRATE_LAUNCH_VARS,
        ),
        file_and_shell_suite(
            tmp_path,
            owner="o",
            tasks=TaskTable(substrate_home() / "bash"),
            environment_exclusions=SUBSTRATE_LAUNCH_VARS,
        ),
    )
    task_id = _start(one)
    try:
        with pytest.raises(KeyError):
            two["bash_output"].run(two["bash_output"].args_type(task_id))
    finally:
        one["bash_stop"].run(one["bash_stop"].args_type(task_id))


def _suite(tmp_path: Path) -> tuple[dict[str, Any], TaskTable, Path]:
    folder = tmp_path / "bash"
    tasks = TaskTable(folder)
    suite = file_and_shell_suite(
        tmp_path, owner="o", tasks=tasks, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )
    return suite, tasks, folder


def _files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file())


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
    task_id = _start(suite)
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
