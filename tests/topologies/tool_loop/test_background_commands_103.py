# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""UI sprint 103: supervised background commands for the bash tool.

One test per invariant on process/sprints/sprint-103-supervised-background-commands.md. Reference
behaviour: Claude Code's Bash tool (code.claude.com/docs/en/tools-reference, "Background commands").
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

import pytest

from substrate.agents.tools.shell_tool import (
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
    bash,
    bash_output,
    bash_stop,
    bash_tasks,
)
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from tests.support.session_build import session_config
from tests.support.tool_bytes import positional


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def _wait(pred: Any, seconds: float = 10.0) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if pred():
            return True
        time.sleep(0.05)
    return pred()


# The table the directly-called tool bodies share; the test_6 session builds with its registry's.
TASKS = TaskTable(substrate_home() / "bash")


@pytest.fixture
def owner(tmp_path: Path) -> Any:
    who = f"test:{tmp_path}"
    yield who
    TASKS.stop_owner(who, "test teardown")


def test_1_run_in_background_returns_at_once_and_output_is_read_later(
    tmp_path: Path, owner: str
) -> None:
    t0 = time.monotonic()
    r = bash(tmp_path, owner, TASKS, positional(Bash, ["sleep 1; echo built", None, True]))
    assert time.monotonic() - t0 < 2
    assert r["status"] == "running" and r["task_id"].startswith("bg_")
    assert _wait(
        lambda: (
            bash_output(owner, TASKS, positional(BashOutput, [r["task_id"]]))["status"] == "exited"
        )
    )
    out = bash_output(owner, TASKS, positional(BashOutput, [r["task_id"]]))
    assert out["exit"] == 0 and out["stdout"] == "built\n"
    nxt = bash_output(owner, TASKS, positional(BashOutput, [r["task_id"], out["next_offset"]]))
    assert nxt["stdout"] == "", "reading from next_offset returns only new output"


def test_2_foreground_timeout_moves_to_background_except_sleep(tmp_path: Path, owner: str) -> None:
    killed = bash(tmp_path, owner, TASKS, positional(Bash, ["sleep 5; echo never", 1]))
    assert killed.get("timed_out") is True and "never" not in killed["stdout"]

    moved = bash(
        tmp_path,
        owner,
        TASKS,
        positional(Bash, ["python3 -c \"import time; time.sleep(3); print('done')\"", 1]),
    )
    assert moved["moved_to_background"] is True and moved["exit"] is None
    tid = moved["task_id"]
    assert _wait(
        lambda: bash_output(owner, TASKS, positional(BashOutput, [tid]))["status"] == "exited",
        15,
    )
    assert bash_output(owner, TASKS, positional(BashOutput, [tid]))["stdout"] == "done\n"


def test_3_stop_kills_the_group_and_a_descendant_that_left_it(tmp_path: Path, owner: str) -> None:
    pidfile = tmp_path / "setsid.pid"
    cmd = (
        f'python3 -c "import os,time; os.setsid(); time.sleep(60)" & echo $! > {pidfile}; sleep 60'
    )
    r = bash(tmp_path, owner, TASKS, positional(Bash, [cmd, None, True]))
    assert _wait(lambda: pidfile.exists() and pidfile.read_text().strip() != "")
    escapee = int(pidfile.read_text())
    assert _wait(lambda: _alive(escapee))
    stopped = bash_stop(owner, TASKS, positional(BashStop, [r["task_id"]]))
    assert stopped["status"] == "stopped"
    assert _wait(lambda: not _alive(escapee), 5), "a child that called setsid() survived bash_stop"


def test_4_leftover_children_become_a_task_the_owner_stops(tmp_path: Path, owner: str) -> None:
    pidfile = tmp_path / "child.pid"
    t0 = time.monotonic()
    r = bash(tmp_path, owner, TASKS, positional(Bash, [f"sleep 30 & echo $! > {pidfile}; echo hi"]))
    assert time.monotonic() - t0 < 3, "a backgrounded child held the call open"
    assert r["exit"] == 0 and r["stdout"] == "hi\n"
    tid = r["background_task_id"]
    assert bash_output(owner, TASKS, positional(BashOutput, [tid]))["status"] == "running"
    child = int(pidfile.read_text())
    assert TASKS.stop_owner(owner, "session ended") == 1
    assert _wait(lambda: not _alive(child), 5), "the leftover child outlived its owner"


def test_6_session_end_and_delete_stop_the_sessions_tasks(tmp_path: Path) -> None:
    from substrate.agents.deterministic_responder import DeterministicResponder
    from substrate.session import SessionEndRequested, UserMessage, session_topology
    from substrate.session.registry import SessionManifest, SessionRegistry

    def factory(m: SessionManifest, first: Any = None) -> Any:
        return session_topology(
            config=session_config(
                driver=DeterministicResponder(seed=0),
                tools={},
                turn_max_steps=4,
                session_id=m.session_id,
                workspace_path=m.workspace,
                first_turn_user_message=first,
            )
        )

    reg = SessionRegistry(base=tmp_path / "sessions", session_topology_factory=factory)
    tasks = TaskTable(
        substrate_home() / "bash"
    )  # the owner's table; its callback is what stops a session's tasks
    reg.register_on_session_end(lambda sid, because: tasks.stop_owner(sid, because))
    for sid, how in (("s_00000000000000e1", "end"), ("s_00000000000000d1", "delete")):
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
        r = bash(tmp_path, sid, tasks, positional(Bash, ["sleep 30", None, True]))
        if how == "end":
            reg.turn_sync(sid, SessionEndRequested(session_id=sid, source="user"))
            because = "its session ended"
        else:
            reg.delete(sid)
            because = "its session was deleted"
        task = tasks.get(sid, r["task_id"])
        assert task.poll() == "stopped" and task.stopped_because == because, how


def test_7_output_over_the_cap_stops_the_task(
    tmp_path: Path, owner: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(TASKS, "_cap", 20_000)
    cmd = "python3 -c \"import sys,time\nwhile True:\n sys.stdout.write('x'*1000); sys.stdout.flush(); time.sleep(0.005)\""
    r = bash(tmp_path, owner, TASKS, positional(Bash, [cmd, None, True]))
    assert _wait(
        lambda: (
            bash_output(owner, TASKS, positional(BashOutput, [r["task_id"]]))["status"] == "stopped"
        ),
        10,
    )
    out = bash_output(owner, TASKS, positional(BashOutput, [r["task_id"]]))
    assert "output passed 20000 bytes" in (out["stopped_because"] or "")
    assert (
        "output passed 20000 bytes" in Path(TASKS.get(owner, r["task_id"]).stderr_file).read_text()
    )


def test_8_status_never_says_running_after_the_end(tmp_path: Path, owner: str) -> None:
    done = bash(tmp_path, owner, TASKS, positional(Bash, ["true", None, True]))
    stopped = bash(tmp_path, owner, TASKS, positional(Bash, ["sleep 30", None, True]))
    bash_stop(owner, TASKS, positional(BashStop, [stopped["task_id"]]))
    assert _wait(
        lambda: (
            bash_output(owner, TASKS, positional(BashOutput, [done["task_id"]]))["status"]
            == "exited"
        )
    )
    assert (
        bash_output(owner, TASKS, positional(BashOutput, [stopped["task_id"]]))["status"]
        == "stopped"
    )
    statuses = {
        t["task_id"]: t["status"] for t in bash_tasks(owner, TASKS, positional(BashTasks, []))
    }
    assert statuses == {done["task_id"]: "exited", stopped["task_id"]: "stopped"}


def test_another_owner_cannot_see_or_stop_a_task(tmp_path: Path, owner: str) -> None:
    r = bash(tmp_path, owner, TASKS, positional(Bash, ["sleep 30", None, True]))
    with pytest.raises(KeyError):
        bash_stop("someone-else", TASKS, positional(BashStop, [r["task_id"]]))
    assert bash_tasks("someone-else", TASKS, positional(BashTasks, [])) == []
