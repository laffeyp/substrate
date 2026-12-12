# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

from pathlib import Path
from typing import Any

from substrate.agents.tools.background_tasks import TaskTable
from substrate.agents.tools.shell_tool import Bash, bash
from substrate.home import substrate_home
from tests.support.session_build import session_config
from substrate.agents.testing.tool_arguments import positional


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
