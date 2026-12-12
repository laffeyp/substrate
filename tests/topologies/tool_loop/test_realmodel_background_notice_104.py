# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""UI sprint 104 observation contract: a real model learns that its background task ended.

The model starts `sleep 2; echo READY-104` in the background, then runs a foreground `sleep 4`,
and is told not to call bash_output. Its answer can name READY-104 only if the
BackgroundTaskEnded notice reached it.
"""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from substrate.session.vocabulary import turn_replies
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.ollama.responder import OllamaResponder
from substrate.session import UserMessage, session_topology
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS
from tests.support.session_build import session_config

pytestmark = [pytest.mark.realmodel]

_DRIVER = "kimi-k2.7-code:cloud"  # the app's default driver


@pytest.mark.timeout(300)
async def test_model_hears_its_background_task_end(tmp_path: Path) -> None:
    try:
        names = {
            m["name"]
            for m in httpx.get("http://localhost:11434/api/tags", timeout=4).json()["models"]
        }
    except Exception as exc:  # noqa: BLE001 — unreachable Ollama is a SKIP
        pytest.skip(f"Ollama not reachable ({type(exc).__name__})")
    if _DRIVER not in names:
        pytest.skip(f"model absent: {_DRIVER}")

    workspace = tmp_path / "workspace"
    workspace.mkdir()
    sid = "s_realmodel_notice_104"
    tasks = TaskTable(substrate_home() / "bash")
    suite = file_and_shell_suite(
        workspace, owner=sid, tasks=tasks, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )
    task = (
        "Step 1: call bash with cmd 'sleep 2; echo READY-104' and run_in_background true. "
        "Step 2: call bash with cmd 'sleep 4'. "
        "Do not call bash_output. Then tell me exactly what the background task printed."
    )
    topo = session_topology(
        config=session_config(
            driver=OllamaResponder(
                _DRIVER, temperature=0, system="Use the tools exactly as instructed."
            ),
            driver_name=_DRIVER,
            driver_context_tokens=8192,
            tools={k: suite[k] for k in ("bash", "bash_output", "bash_stop")},
            max_turns=4,
            turn_max_steps=8,
            session_id=sid,
            workspace_path=str(workspace),
            tasks=tasks,
            first_turn_user_message=UserMessage(
                text=task, turn_index=0, assembled_prompt=task, slash_source="test"
            ),
        )
    )
    try:
        await Runtime(tmp_path / "record", persistent=True).run(topo)
        envs = list(read_record(tmp_path / "record", resolve_blobs=True))
        kinds = [e["kind"] for e in envs]
        assert "BackgroundTaskEnded" in kinds, f"no notice on the record: {kinds}"
        assert "bash_output" not in [e["payload"]["tool"] for e in envs if e["kind"] == "ToolCall"]
        reply_seq, final = turn_replies(envs)[-1]
        notice_seq = next(e["seq"] for e in envs if e["kind"] == "BackgroundTaskEnded")
        assert notice_seq < reply_seq
        assert "READY-104" in final, final
    finally:
        tasks.stop_owner(sid, "test teardown")
