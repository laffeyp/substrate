# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Card 447 (inverted by card 503): the held-run table is the daemon's, not a module global and not the registry's.

The invariant: the run tool a session is built with, the model step's drain, the daemon's listing
and the end-of-session callback the owner registers on the registry hold the SAME `RunTable`, so a run a session starts is listed,
reported once at the next step, and stopped when the session ends.
"""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Any

import pytest

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session.runs import hold
from substrate.session.run import RunSpec
from substrate.session import SessionEndRequested, UserMessage, session_topology
from substrate.session.vocabulary import RunRole, RunSession
from substrate.session.registry import SessionManifest, SessionRegistry
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS
from substrate.session.workspace import ensure_repository
from tests.support.session_build import session_config
from substrate.agents.testing.tool_arguments import run_decoded

pytestmark = pytest.mark.filterwarnings(r"ignore:session_topology\(record_root=None\)")

WRITE_AND_COMMIT = [("write_file", ["b.txt", "b\n"]), ("bash", ["git add -A && git commit -qm b"])]
SLOW = [("bash", ["sleep 30"])]

_TABLES: list[hold.RunTable] = []


def _registry(
    tmp_path: Path, name: str, tools: dict[str, Any]
) -> tuple[SessionRegistry, hold.RunTable]:
    """A registry whose sessions are built with `make_run_tool(runs=runs)` and
    `SessionConfig.runs=runs`, and whose session-end callback stops that same `runs`, as the daemon
    wires them; each session's run tool is kept in `tools`."""
    runs = hold.RunTable()

    def factory(m: SessionManifest, first: Any = None) -> Any:
        tools[m.session_id] = hold.make_run_tool(m.session_id, runs)
        return session_topology(
            config=session_config(
                driver=DeterministicResponder(seed=0),
                tools={"run": tools[m.session_id]},
                turn_max_steps=4,
                session_id=m.session_id,
                workspace_path=m.workspace,
                first_turn_user_message=first,
                runs=runs,
            )
        )

    reg = SessionRegistry(base=tmp_path / name, session_topology_factory=factory)
    reg.register_on_session_end(lambda sid, _because: runs.stop_owner(sid))
    _TABLES.append(runs)
    return reg, runs


@pytest.fixture(autouse=True)
def _cleanup() -> Any:
    yield
    while _TABLES:
        runs = _TABLES.pop()
        for row_owner in list(runs._runs):
            runs.stop_owner(row_owner)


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


def _start_run(runs: hold.RunTable, tmp_path: Path, sid: str, run_id: str, script: Any) -> None:
    """Start a held run for `sid` in the registry's table; its worker runs `script`."""
    repo = tmp_path / f"repo_{run_id}"
    repo.mkdir()
    (repo / "a.txt").write_text("a\n")
    ensure_repository(repo)
    base = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    worker = session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=0),
            tools=file_and_shell_suite(
                repo,
                owner="test",
                tasks=TaskTable(substrate_home() / "bash"),
                environment_exclusions=SUBSTRATE_LAUNCH_VARS,
            ),
            session_id=f"s_{run_id}",
            workspace_path=str(repo),
            script=script,
            run=RunSpec(worktree=repo, base=base, first_message="add b.txt"),
        )
    )
    root = tmp_path / f"rec_{run_id}"
    sessions = [RunSession(session_id=f"s_{run_id}", role=RunRole.WORKER, record_root=str(root))]
    runs.start(sid, run_id, "build", sessions, worker, root)


def _wait(runs: hold.RunTable, owner: str, run_id: str) -> None:
    deadline = time.monotonic() + 60
    while runs.running(owner, run_id):
        assert time.monotonic() < deadline, "the run did not end"
        time.sleep(0.05)


def test_the_module_global_is_gone(tmp_path: Path) -> None:
    assert not hasattr(hold, "TABLE")
    assert not hasattr(SessionRegistry(base=tmp_path / "sessions"), "runs")


def test_a_run_a_session_starts_is_listed_and_stopped_when_the_session_ends(
    tmp_path: Path,
) -> None:
    tools: dict[str, Any] = {}
    reg, runs = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447e1"
    _open(reg, tmp_path, sid)
    _start_run(runs, tmp_path, sid, "r_447a", SLOW)
    (row,) = runs.listing(sid)  # the daemon's endpoint reads this table
    assert row["run_id"] == "r_447a" and row["running"] is True
    # the session's own run tool reaches the same run
    tool = tools[sid]
    assert run_decoded(tool, [{"run_id": "r_447a", "action": "events"}])["events"] is not None
    reg.turn_sync(sid, SessionEndRequested(session_id=sid, source="user"))
    _wait(runs, sid, "r_447a")  # the stop asks the run's session to end; it ends `stopped`
    (row,) = runs.listing(sid)
    assert row["outcome"] == "stopped"


def test_a_run_a_session_starts_is_stopped_when_the_session_is_deleted(tmp_path: Path) -> None:
    tools: dict[str, Any] = {}
    reg, runs = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447d1"
    _open(reg, tmp_path, sid)
    _start_run(runs, tmp_path, sid, "r_447b", SLOW)
    reg.delete(sid)
    _wait(runs, sid, "r_447b")
    assert runs.listing(sid)[0]["outcome"] == "stopped"


def test_the_run_tool_stops_the_run_the_session_started(tmp_path: Path) -> None:
    tools: dict[str, Any] = {}
    reg, runs = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447f1"
    _open(reg, tmp_path, sid)
    _start_run(runs, tmp_path, sid, "r_447c", SLOW)
    assert run_decoded(tools[sid], [{"run_id": "r_447c", "action": "stop"}])["ok"] is True
    _wait(runs, sid, "r_447c")
    assert runs.listing(sid)[0]["outcome"] == "stopped"


def test_the_model_step_drains_the_end_from_the_registrys_table(tmp_path: Path) -> None:
    tools: dict[str, Any] = {}
    reg, runs = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447c1"
    _open(reg, tmp_path, sid)
    _start_run(runs, tmp_path, sid, "r_447d", WRITE_AND_COMMIT)
    _wait(runs, sid, "r_447d")
    reg.turn_sync(
        sid, UserMessage(text="and?", turn_index=1, assembled_prompt="and?", slash_source="user")
    )
    # the step took the end out of the registry's table; a second drain finds nothing
    assert runs.drain_ended(sid) == []


def test_two_registries_hold_independent_tables(tmp_path: Path) -> None:
    tools_a: dict[str, Any] = {}
    tools_b: dict[str, Any] = {}
    reg_a, runs_a = _registry(tmp_path, "a", tools_a)
    reg_b, runs_b = _registry(tmp_path, "b", tools_b)
    assert runs_a is not runs_b
    sid = "s_00000000000447a1"  # the same session id in both: only the table tells them apart
    _open(reg_a, tmp_path, sid)
    _open(reg_b, tmp_path, sid)
    _start_run(runs_a, tmp_path, sid, "r_447e", SLOW)
    assert runs_b.listing(sid) == []
    reg_b.turn_sync(sid, SessionEndRequested(session_id=sid, source="user"))
    assert runs_a.running(sid, "r_447e"), "ending the session in registry B left A's run alone"


def test_a_run_tool_built_without_a_table_gets_its_own_fresh_one() -> None:
    one, two = hold.make_run_tool("o"), hold.make_run_tool("o")
    with pytest.raises(ValueError, match="this session has no runs"):
        run_decoded(one, [{"run_id": "r_x", "action": "stop"}])
    assert one is not two
