# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Card 447: the held-run table is a `SessionRegistry` field, not a module global.

The invariant: the run tool a session is built with, the model step's drain, the daemon's listing
and the registry's session-end stop hold the SAME `RunTable`, so a run a session starts is listed,
reported once at the next step, and stopped when the session ends.
"""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Any

import pytest

from substrate.adapters import DeterministicResponder
from substrate.topologies.runs import hold
from substrate.topologies.runs.run import RunSpec
from substrate.topologies.session import SessionEndRequested, UserMessage, session_topology
from substrate.topologies.session.vocabulary import RunRole, RunSession
from substrate.topologies.session_registry import SessionManifest, SessionRegistry
from substrate.topologies.tool_loop.tools import full_suite
from substrate.topologies.workspace import ensure_repository
from tests.support.session_build import session_config
from tests.support.tool_bytes import run_decoded

pytestmark = pytest.mark.filterwarnings(r"ignore:session_topology\(record_root=None\)")

WRITE_AND_COMMIT = [("write_file", ["b.txt", "b\n"]), ("bash", ["git add -A && git commit -qm b"])]
SLOW = [("bash", ["sleep 30"])]

_REGISTRIES: list[SessionRegistry] = []


def _registry(tmp_path: Path, name: str, tools: dict[str, Any]) -> SessionRegistry:
    """A registry whose sessions are built with `make_run_tool(runs=reg.runs)` and
    `SessionConfig.runs=reg.runs`, as the daemon builds them; each session's run tool is kept in
    `tools`."""

    def factory(m: SessionManifest, first: Any = None) -> Any:
        tools[m.session_id] = hold.make_run_tool(m.session_id, reg.runs)
        return session_topology(
            config=session_config(
                driver=DeterministicResponder(seed=0),
                tools={"run": tools[m.session_id]},
                turn_max_steps=4,
                session_id=m.session_id,
                workspace_path=m.workspace,
                first_turn_user_message=first,
                runs=reg.runs,
            )
        )

    reg = SessionRegistry(base=tmp_path / name, session_topology_factory=factory)
    _REGISTRIES.append(reg)
    return reg


@pytest.fixture(autouse=True)
def _cleanup() -> Any:
    yield
    while _REGISTRIES:
        reg = _REGISTRIES.pop()
        for row_owner in list(reg.runs._runs):
            reg.runs.stop_owner(row_owner)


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


def _start_run(reg: SessionRegistry, tmp_path: Path, sid: str, run_id: str, script: Any) -> None:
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
            tools=full_suite(repo),
            session_id=f"s_{run_id}",
            workspace_path=str(repo),
            script=script,
            run=RunSpec(worktree=repo, base=base, first_message="add b.txt"),
        )
    )
    root = tmp_path / f"rec_{run_id}"
    sessions = [RunSession(session_id=f"s_{run_id}", role=RunRole.WORKER, record_root=str(root))]
    reg.runs.start(sid, run_id, "build", sessions, worker, root)


def _wait(reg: SessionRegistry, owner: str, run_id: str) -> None:
    deadline = time.monotonic() + 60
    while reg.runs.running(owner, run_id):
        assert time.monotonic() < deadline, "the run did not end"
        time.sleep(0.05)


def test_the_module_global_is_gone(tmp_path: Path) -> None:
    assert not hasattr(hold, "TABLE")
    assert isinstance(SessionRegistry(base=tmp_path / "sessions").runs, hold.RunTable)


def test_a_run_a_session_starts_is_listed_and_stopped_when_the_session_ends(
    tmp_path: Path,
) -> None:
    tools: dict[str, Any] = {}
    reg = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447e1"
    _open(reg, tmp_path, sid)
    _start_run(reg, tmp_path, sid, "r_447a", SLOW)
    (row,) = reg.runs.listing(sid)  # the daemon's endpoint reads this table
    assert row["run_id"] == "r_447a" and row["running"] is True
    # the session's own run tool reaches the same run
    tool = tools[sid]
    assert run_decoded(tool, [{"run_id": "r_447a", "action": "events"}])["events"] is not None
    reg.turn_sync(sid, SessionEndRequested(session_id=sid, source="user"))
    _wait(reg, sid, "r_447a")  # the stop asks the run's session to end; it ends `stopped`
    (row,) = reg.runs.listing(sid)
    assert row["outcome"] == "stopped"


def test_a_run_a_session_starts_is_stopped_when_the_session_is_deleted(tmp_path: Path) -> None:
    tools: dict[str, Any] = {}
    reg = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447d1"
    _open(reg, tmp_path, sid)
    _start_run(reg, tmp_path, sid, "r_447b", SLOW)
    reg.delete(sid)
    _wait(reg, sid, "r_447b")
    assert reg.runs.listing(sid)[0]["outcome"] == "stopped"


def test_the_run_tool_stops_the_run_the_session_started(tmp_path: Path) -> None:
    tools: dict[str, Any] = {}
    reg = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447f1"
    _open(reg, tmp_path, sid)
    _start_run(reg, tmp_path, sid, "r_447c", SLOW)
    assert run_decoded(tools[sid], [{"run_id": "r_447c", "action": "stop"}])["ok"] is True
    _wait(reg, sid, "r_447c")
    assert reg.runs.listing(sid)[0]["outcome"] == "stopped"


def test_the_model_step_drains_the_end_from_the_registrys_table(tmp_path: Path) -> None:
    tools: dict[str, Any] = {}
    reg = _registry(tmp_path, "sessions", tools)
    sid = "s_00000000000447c1"
    _open(reg, tmp_path, sid)
    _start_run(reg, tmp_path, sid, "r_447d", WRITE_AND_COMMIT)
    _wait(reg, sid, "r_447d")
    reg.turn_sync(
        sid, UserMessage(text="and?", turn_index=1, assembled_prompt="and?", slash_source="user")
    )
    # the step took the end out of the registry's table; a second drain finds nothing
    assert reg.runs.drain_ended(sid) == []


def test_two_registries_hold_independent_tables(tmp_path: Path) -> None:
    tools_a: dict[str, Any] = {}
    tools_b: dict[str, Any] = {}
    reg_a = _registry(tmp_path, "a", tools_a)
    reg_b = _registry(tmp_path, "b", tools_b)
    assert reg_a.runs is not reg_b.runs
    sid = "s_00000000000447a1"  # the same session id in both: only the table tells them apart
    _open(reg_a, tmp_path, sid)
    _open(reg_b, tmp_path, sid)
    _start_run(reg_a, tmp_path, sid, "r_447e", SLOW)
    assert reg_b.runs.listing(sid) == []
    reg_b.turn_sync(sid, SessionEndRequested(session_id=sid, source="user"))
    assert reg_a.runs.running(sid, "r_447e"), "ending the session in registry B left A's run alone"


def test_a_run_tool_built_without_a_table_gets_its_own_fresh_one() -> None:
    one, two = hold.make_run_tool("o"), hold.make_run_tool("o")
    with pytest.raises(ValueError, match="this session has no runs"):
        run_decoded(one, [{"run_id": "r_x", "action": "stop"}])
    assert one is not two
